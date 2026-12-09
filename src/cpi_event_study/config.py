"""Project settings: which series to download and how to measure their moves."""

# CPI series on FRED / ALFRED (seasonally adjusted index levels).
# Core CPI (ex food and energy) is the print markets and the Fed focus on most.
CPI_SERIES = {
    "core": "CPILFESL",
    "headline": "CPIAUCSL",
}

# Daily market series on FRED.
# unit "bp"    -> yield or rate in %, change expressed in basis points
# unit "pct"   -> price or index level, change expressed as a log return in %
# unit "level" -> change expressed in points (used for the VIX)
MARKET_SERIES = {
    "UST2Y": ("DGS2", "bp"),        # 2-year Treasury yield: most sensitive to Fed expectations
    "UST10Y": ("DGS10", "bp"),      # 10-year Treasury yield
    "BEI5Y": ("T5YIE", "bp"),       # 5-year breakeven inflation rate
    "USD_BROAD": ("DTWEXBGS", "pct"),  # Fed broad trade-weighted dollar index
    "SPX": ("SP500", "pct"),        # S&P 500 (FRED only keeps about 10 years of history)
    "VIX": ("VIXCLS", "level"),     # CBOE VIX
}

# First release date included in the event study.
SAMPLE_START = "2012-01-01"

# Observations downloaded before SAMPLE_START so the forecast model has history.
DOWNLOAD_START = "2005-01-01"

# Split between the low-inflation regime and the post-2021 inflation regime.
REGIME_BREAK = "2021-01-01"

# Minimum number of past releases before the AR(1) forecast is used.
AR_MIN_OBS = 36

# Window (in releases) for the rolling sensitivity chart.
ROLLING_WINDOW = 24

# A CPI print is normally published 10 to 20 days after the end of the month.
# Releases whose first vintage appears later than this (counted from the first
# day of the reference month) are treated as data artefacts and dropped.
MAX_RELEASE_LAG_DAYS = 75
