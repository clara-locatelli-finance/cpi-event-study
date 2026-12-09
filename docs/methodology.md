# Methodology and limitations

## 1. Why real-time CPI data

CPI is revised: the seasonal factors are re-estimated every year and the last five years of seasonally adjusted data change. Using today's series would mean testing market reactions against numbers that did not exist on release day.

ALFRED stores every published vintage of CPILFESL with the period during which it was the official figure. For each reference month the code takes:

- the release date: first day the month's value appears in ALFRED,
- the month's index level as first published,
- the previous month's index level as known on that same day,

and computes the month-on-month change from these two numbers. Months whose first vintage appears more than 75 days after the start of the month are dropped, because that pattern means ALFRED's coverage started later, not that the CPI was published late.

The MoM is computed from the index, so it is not rounded to one decimal like the BLS headline figure. The difference is at most 0.05pp.

## 2. Measuring the surprise without survey data

The standard surprise is actual minus consensus (Bloomberg or Reuters survey of economists). That history is not freely available, so this project uses a model-based expectation built only from information available before each release:

- **Main proxy, AR(1):** mom_t = c + phi * mom_(t-1), estimated by OLS on all prints published before the release (expanding window, minimum 36 prints).
- **Robustness proxy:** mean of the three previous prints.

What this implies:

- The proxy ignores information economists use (energy prices, used car prices, rent indices, Cleveland Fed nowcast). Part of what the model calls a surprise was expected by the market.
- That error in the regressor biases the estimated sensitivity towards zero (attenuation bias). The betas are best read as lower bounds of the true sensitivity to a consensus surprise.
- The CPI-day vs other-day comparison does not depend on the proxy, which is why it is reported first.

## 3. Event window

CPI is released at 8:30 am New York time. Every market series used here is an end-of-day value (Treasury yields from the H.15 release, S&P 500 and VIX closes, the dollar index fixing). The change from the previous business day's close to release-day close therefore contains the release.

A daily window also contains everything else that happened that day. Intraday data around 8:30 would isolate the CPI effect better but is not freely available.

## 4. Regressions

For each asset: change on release day = a + b x (surprise in units of 0.1pp) + error.

- b reads as "average move for a core CPI print 0.1pp above expectations".
- Standard errors are heteroskedasticity-robust (HC1). Releases are a month apart, so serial correlation between events is limited.
- The sample is split at January 2021 to compare the low-inflation regime with the period of high inflation and Fed tightening. The split date is a choice, not an estimated break; it can be changed in `config.py`.

## 5. Known limitations

- Model-based surprise instead of consensus (see section 2).
- Daily rather than intraday window; other news on the same day adds noise.
- Some CPI days coincide with other events (Fed speakers, auctions). They are not removed.
- FRED only keeps about 10 years of S&P 500 history, so the equity sample is shorter than the others.
- The post-2021 subsample has fewer releases, so its estimates are less precise.

## 6. Possible extensions

- Replace the proxy with consensus data (Bloomberg ECO) when available and compare.
- Use the Cleveland Fed inflation nowcast as a richer market-style expectation.
- Add intraday futures data (2-year Treasury futures) around 8:30.
- Compare core and headline surprises, or extend to euro area HICP.
