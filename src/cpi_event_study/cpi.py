"""Rebuild the CPI prints as they were published (real-time data).

Using today's revised CPI would be a look-ahead bias: on release day markets
reacted to the first print, not to the figure revised years later. For each
reference month we therefore take:
  * the release date = first day the value appeared in ALFRED,
  * the index level of that month as first published,
  * the index level of the previous month as known on that same day
    (it may have been revised, e.g. by the annual seasonal factor update),
and compute the month-on-month change from those two numbers.
"""

import pandas as pd

from .config import MAX_RELEASE_LAG_DAYS


def value_as_of(vintages, month, as_of):
    """Value of `month` as published on date `as_of`, or None if unknown."""
    rows = vintages[
        (vintages["date"] == month)
        & (vintages["realtime_start"] <= as_of)
        & (vintages["realtime_end"] >= as_of)
    ]
    if rows.empty:
        return None
    return float(rows["value"].iloc[-1])


def build_release_table(vintages, max_lag_days=MAX_RELEASE_LAG_DAYS):
    """One row per CPI release: reference month, release date and first-print MoM (%)."""
    vintages = vintages.dropna(subset=["value"])
    release_dates = vintages.groupby("date")["realtime_start"].min()

    rows = []
    for month, release_date in release_dates.items():
        lag = (release_date - month).days
        if lag > max_lag_days:
            # The first vintage stored is much later than a normal CPI release:
            # ALFRED coverage starts after this month, so the date is not reliable.
            continue
        current = value_as_of(vintages, month, release_date)
        previous = value_as_of(vintages, month - pd.DateOffset(months=1), release_date)
        if current is None or previous is None:
            continue
        rows.append({
            "ref_month": month,
            "release_date": release_date,
            "index_level": current,
            "mom": (current / previous - 1) * 100,
        })

    return pd.DataFrame(rows).sort_values("release_date").reset_index(drop=True)
