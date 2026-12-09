"""Event study: how do markets move on CPI release days?

Two complementary tests:
1. Do markets move more on CPI days than on other days?
   (does not depend on the surprise proxy at all)
2. Does the size and sign of the move follow the size and sign of the surprise?
   OLS of the release-day change on the surprise, with heteroskedasticity-robust
   (HC1) standard errors, on the full sample and on each inflation regime.
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats


def build_event_panel(releases, changes):
    """Join each release with the market changes observed on its release date."""
    panel = releases.merge(changes, left_on="release_date", right_index=True, how="inner")
    return panel.reset_index(drop=True)


def regime_samples(panel, regime_break, date_col="release_date"):
    cut = pd.Timestamp(regime_break)
    return {
        "Full sample": panel,
        f"Before {cut.year}": panel[panel[date_col] < cut],
        f"{cut.year} onwards": panel[panel[date_col] >= cut],
    }


def surprise_regressions(panel, assets, surprise_col, regime_break):
    """Sensitivity of each asset to a +0.1pp CPI surprise, by regime."""
    rows = []
    for sample_name, sample in regime_samples(panel, regime_break).items():
        for asset in assets:
            data = sample[[asset, surprise_col]].dropna()
            if len(data) < 12:
                continue
            x = sm.add_constant(data[surprise_col] * 10)  # 1 unit = 0.1pp surprise
            fit = sm.OLS(data[asset], x).fit(cov_type="HC1")
            rows.append({
                "sample": sample_name,
                "asset": asset,
                "beta_per_0.1pp": fit.params.iloc[1],
                "std_err": fit.bse.iloc[1],
                "t_stat": fit.tvalues.iloc[1],
                "p_value": fit.pvalues.iloc[1],
                "r_squared": fit.rsquared,
                "n_events": int(fit.nobs),
            })
    return pd.DataFrame(rows)


def abs_move_comparison(changes, release_dates, assets, regime_break):
    """Average absolute move on CPI days vs all other days, by regime.

    p_value comes from Welch's t-test on absolute moves (CPI days vs other days).
    """
    is_cpi_day = changes.index.isin(pd.DatetimeIndex(release_dates))
    frame = changes.assign(cpi_day=is_cpi_day, date=changes.index)
    rows = []
    for sample_name, sample in regime_samples(frame, regime_break, date_col="date").items():
        sample = sample[sample["date"] >= pd.Timestamp(release_dates.min())]
        for asset in assets:
            moves = sample[[asset, "cpi_day"]].dropna()
            on = moves.loc[moves["cpi_day"], asset].abs()
            off = moves.loc[~moves["cpi_day"], asset].abs()
            if len(on) < 12:
                continue
            rows.append({
                "sample": sample_name,
                "asset": asset,
                "mean_abs_cpi_days": on.mean(),
                "mean_abs_other_days": off.mean(),
                "ratio": on.mean() / off.mean(),
                "p_value": stats.ttest_ind(on, off, equal_var=False).pvalue,
                "n_cpi_days": len(on),
            })
    return pd.DataFrame(rows)


def rolling_beta(panel, asset, surprise_col, window):
    """Rolling OLS slope of the asset change on the surprise (per 0.1pp)."""
    data = panel[["release_date", asset, surprise_col]].dropna().reset_index(drop=True)
    betas = []
    for end in range(window, len(data) + 1):
        chunk = data.iloc[end - window:end]
        x = chunk[surprise_col] * 10
        betas.append({
            "release_date": chunk["release_date"].iloc[-1],
            "beta": np.polyfit(x, chunk[asset], 1)[0],
        })
    return pd.DataFrame(betas)
