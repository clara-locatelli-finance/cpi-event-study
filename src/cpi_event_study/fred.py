"""Download data from the FRED / ALFRED API (free key required).

Get a key at https://fred.stlouisfed.org/docs/api/api_key.html and expose it as
the environment variable FRED_API_KEY. Never commit the key to GitHub.
"""

import hashlib
import json
import os
from pathlib import Path

import pandas as pd
import requests

BASE_URL = "https://api.stlouisfed.org/fred/series/observations"
CACHE_DIR = Path("data/raw")
FAR_FUTURE = pd.Timestamp("2262-04-01")  # latest date pandas can represent


def get_api_key(api_key=None):
    """Return the API key passed in, or the FRED_API_KEY environment variable."""
    key = api_key or os.environ.get("FRED_API_KEY")
    if not key:
        raise RuntimeError(
            "No FRED API key found. Create one for free at "
            "https://fred.stlouisfed.org/docs/api/api_key.html and set FRED_API_KEY."
        )
    return key


def _cache_path(series_id, realtime, observation_start):
    tag = hashlib.md5(f"{series_id}|{realtime}|{observation_start}".encode()).hexdigest()[:8]
    return CACHE_DIR / f"{series_id}_{'vintages' if realtime else 'latest'}_{tag}.json"


def fetch_observations(series_id, api_key, realtime=False,
                       observation_start="2005-01-01", use_cache=True):
    """Return a DataFrame of observations for one series.

    realtime=False: latest revised values (used for daily market data).
    realtime=True:  every vintage of every value, with the period during which
                    it was the published figure (realtime_start / realtime_end).
                    This is what lets us rebuild what markets saw on release day.
    """
    path = _cache_path(series_id, realtime, observation_start)
    if use_cache and path.exists():
        observations = json.loads(path.read_text())
    else:
        params = {
            "series_id": series_id,
            "api_key": api_key,
            "file_type": "json",
            "observation_start": observation_start,
        }
        if realtime:
            params.update(realtime_start="1776-07-04", realtime_end="9999-12-31",
                          output_type=1)
        response = requests.get(BASE_URL, params=params, timeout=60)
        response.raise_for_status()
        observations = response.json()["observations"]
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(observations))

    return parse_observations(observations)


def parse_observations(observations):
    """Turn the raw JSON list into a typed DataFrame.

    FRED writes missing values as "." and the open-ended vintage as 9999-12-31,
    which pandas cannot store, so it is replaced by FAR_FUTURE.
    """
    df = pd.DataFrame(observations)
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    for col in ("realtime_start", "realtime_end"):
        if col in df:
            df[col] = pd.to_datetime(df[col], errors="coerce").fillna(FAR_FUTURE)
    return df
