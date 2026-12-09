"""Daily market data and daily changes.

US CPI is published at 8:30 am New York time, before the stock market opens and
before the end-of-day fixing of every FRED series used here. The close of the
previous business day to the close of release day therefore brackets the news.
"""

import numpy as np
import pandas as pd

from .config import MARKET_SERIES
from .fred import fetch_observations


def load_market_levels(api_key, start, series=MARKET_SERIES, use_cache=True):
    """Wide DataFrame of daily levels, one column per market variable."""
    columns = {}
    for name, (series_id, _unit) in series.items():
        obs = fetch_observations(series_id, api_key, realtime=False,
                                 observation_start=start, use_cache=use_cache)
        columns[name] = obs.set_index("date")["value"]
    return pd.DataFrame(columns).sort_index()


def daily_changes(levels, series=MARKET_SERIES):
    """Change versus the previous day on which each series was observed."""
    changes = {}
    for name, (_series_id, unit) in series.items():
        if name not in levels:
            continue
        s = levels[name].dropna()
        if unit == "bp":
            changes[name] = s.diff() * 100
        elif unit == "pct":
            changes[name] = np.log(s).diff() * 100
        else:
            changes[name] = s.diff()
    return pd.DataFrame(changes).sort_index()


UNIT_LABELS = {"bp": "bp", "pct": "%", "level": "pts"}


def unit_label(name, series=MARKET_SERIES):
    return UNIT_LABELS[series[name][1]]
