"""Measure the CPI "surprise" without survey data.

Desks define the surprise as actual print minus economists' consensus
(Bloomberg / Reuters survey). That consensus history is not freely available,
so this project uses a model-based proxy: what a simple forecaster would have
expected using only the prints already published before release day.

Two proxies are computed so results can be checked for robustness:
  * AR(1): mom_t = c + phi * mom_{t-1}, re-estimated on an expanding window
  * trailing mean: average of the three previous prints

Both are noisier than the true consensus surprise. Measurement error in the
regressor biases the estimated market sensitivity towards zero, so the betas
reported here are best read as lower bounds.
"""

import numpy as np
import pandas as pd

from .config import AR_MIN_OBS


def ar1_forecast(history):
    """One-step-ahead AR(1) forecast fitted by OLS on `history` (1-D array)."""
    y = history[1:]
    x = np.column_stack([np.ones(len(y)), history[:-1]])
    (c, phi), *_ = np.linalg.lstsq(x, y, rcond=None)
    return c + phi * history[-1]


def add_surprises(releases, min_obs=AR_MIN_OBS):
    """Add expected values and surprises (percentage points of MoM CPI)."""
    out = releases.copy()
    mom = out["mom"].to_numpy()

    ar_expected = np.full(len(mom), np.nan)
    for i in range(min_obs, len(mom)):
        ar_expected[i] = ar1_forecast(mom[:i])  # only prints published before release i

    out["expected_ar1"] = ar_expected
    out["expected_mean3"] = pd.Series(mom).shift(1).rolling(3).mean().to_numpy()
    out["surprise_ar1"] = out["mom"] - out["expected_ar1"]
    out["surprise_mean3"] = out["mom"] - out["expected_mean3"]
    return out
