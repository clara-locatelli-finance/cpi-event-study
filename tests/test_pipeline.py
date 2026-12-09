"""Tests on simulated data (no internet needed): python -m pytest -q"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from cpi_event_study.analysis import build_event_panel, surprise_regressions  # noqa: E402
from cpi_event_study.cpi import build_release_table  # noqa: E402
from cpi_event_study.fred import FAR_FUTURE  # noqa: E402
from cpi_event_study.pipeline import run  # noqa: E402
from cpi_event_study.surprise import add_surprises  # noqa: E402


def make_vintages(n_months=180, seed=0):
    """Simulated ALFRED-style vintages: each month first published ~43 days after
    its start, and every value revised once (+0.05 index pt) a year later."""
    rng = np.random.default_rng(seed)
    months = pd.date_range("2005-01-01", periods=n_months, freq="MS")
    mom = 0.2 + 0.3 * np.sin(np.arange(n_months) / 12) + rng.normal(0, 0.1, n_months)
    levels = 200 * np.cumprod(1 + mom / 100)
    rows = []
    for m, lvl in zip(months, levels):
        release = m + pd.Timedelta(days=43)
        revision = release + pd.Timedelta(days=365)
        rows.append({"date": m, "value": lvl, "realtime_start": release,
                     "realtime_end": revision - pd.Timedelta(days=1)})
        rows.append({"date": m, "value": lvl + 0.05, "realtime_start": revision,
                     "realtime_end": FAR_FUTURE})
    return pd.DataFrame(rows), mom


def make_levels(releases, beta_bp_per_01pp=4.0, seed=1):
    """Daily 2y yield where release days move by beta * surprise + noise."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2005-01-03", "2020-12-31")
    moves = pd.Series(rng.normal(0, 3, len(days)), index=days)  # bp
    sur = releases.set_index("release_date")["surprise_ar1"].dropna()
    sur = sur[sur.index.isin(days)]
    moves.loc[sur.index] = beta_bp_per_01pp * sur * 10 + rng.normal(0, 1, len(sur))
    level = 2 + moves.cumsum() / 100
    other = 100 * np.exp(np.cumsum(rng.normal(0, 0.005, len(days))))
    return pd.DataFrame({"UST2Y": level, "SPX": other}, index=days)


def test_release_table_uses_first_print_not_revision():
    vintages, mom = make_vintages()
    table = build_release_table(vintages)
    # First print MoM must equal the simulated MoM (revision happens later).
    np.testing.assert_allclose(table["mom"].to_numpy(), mom[1:], atol=1e-9)
    assert (table["release_date"] - table["ref_month"]).dt.days.eq(43).all()


def test_surprise_uses_only_past_data():
    vintages, _ = make_vintages()
    rel = add_surprises(build_release_table(vintages))
    # Changing a future print must not change earlier forecasts.
    rel2 = rel.copy()
    rel2.loc[rel2.index[-1], "mom"] += 5
    rel2 = add_surprises(rel2[["ref_month", "release_date", "index_level", "mom"]])
    pd.testing.assert_series_equal(rel["expected_ar1"].iloc[:-1],
                                   rel2["expected_ar1"].iloc[:-1])


def test_regression_recovers_known_beta():
    vintages, _ = make_vintages()
    rel = add_surprises(build_release_table(vintages))
    levels = make_levels(rel)
    changes = levels.diff() * 100
    panel = build_event_panel(rel.dropna(subset=["surprise_ar1"]), changes)
    reg = surprise_regressions(panel, ["UST2Y"], "surprise_ar1", "2015-01-01")
    full = reg[reg["sample"] == "Full sample"].iloc[0]
    assert abs(full["beta_per_0.1pp"] - 4.0) < 0.5
    assert full["p_value"] < 0.01


def test_full_pipeline_writes_outputs(tmp_path, monkeypatch):
    import cpi_event_study.config as config
    monkeypatch.setattr(config, "SAMPLE_START", "2009-01-01")
    vintages, _ = make_vintages()
    rel = add_surprises(build_release_table(vintages))
    levels = make_levels(rel)
    run(vintages, levels, out_dir=tmp_path)
    assert (tmp_path / "summary.md").exists()
    for fig in ["abs_moves", "scatter_ust2y", "rolling_beta_ust2y", "surprises"]:
        assert (tmp_path / "figures" / f"{fig}.png").exists()
