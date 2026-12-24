# Heikin Ashi Pure — preliminary XAUUSD M5 zone study

**Status: exploratory development-only result; not a strategy approval.**

- Source: Dukascopy XAUUSD bid M5; 913,782 development bars from 2010-01-01T00:00:00.000Z through 2022-10-11T16:55:00.000Z.
- Full source: 1,142,228 bars. Final 20% begins 2022-10-11T17:00:00.000Z and remains reserved, not evaluated.
- Zone events: 276,459 raw; 196,821 after conservative 12-bar origin clustering.

## Primary results

| Zone | Count | 1R success | Gross expectancy at 1R |
|---|---:|---:|---:|
| 1 candle buy | 58,492 | 45.00% | -0.100 R |
| 1 candle sell | 58,319 | 44.27% | -0.115 R |
| 2 candle buy | 40,149 | 50.04% | 0.001 R |
| 2 candle sell | 39,861 | 49.54% | -0.009 R |

Two-candle overall confidence intervals include 50% (naive Wilson intervals): buy 49.54%–50.53%; sell 49.05%–50.04%. These intervals do not adjust for serial dependence.

## Strongest early differentiator: three or more consecutive Pure candles

The most notable split so far is the length of the same-direction Pure run. A run of at least three Pure candles has a much higher 1R hit rate than a run of only one or two candles.

| Zone construction | Direction | Zones | 1R success | Gross expectancy |
|---|---|---:|---:|---:|
| First candle body | Buy | 20,618 | 54.93% | +0.099 R |
| First candle body | Sell | 20,199 | 55.06% | +0.101 R |
| First two bodies | Buy | 23,469 | 51.41% | +0.028 R |
| First two bodies | Sell | 23,128 | 51.30% | +0.026 R |

This makes the **three-plus Pure run** the leading candidate feature for the next research stage. It is not yet a proven edge: expectancy is gross before costs, zones overlap in market time, and naive Wilson intervals do not correct for dependence. The result must be repeated across chronological subperiods and independent data before being trusted.

## Other findings so far

- Higher-timeframe SMA trend alignment adds little or no improvement inside the two-candle sample.
- The high tick-volume subgroup does not show a consistent meaningful improvement; tick volume is only an activity proxy.
- Wider zones sometimes have better hit rates, but zone width, stop distance, volatility and reward/risk geometry are intertwined. This needs controlled analysis, not a simple filter rule.
- Overall, one-candle and two-candle samples remain negative or approximately flat at 1R before costs. The improvement is concentrated in the three-plus Pure run subgroup.

## Outcome and execution assumptions

- Pure is defined on completed Heikin Ashi bars with zero corresponding wick within 1e-9 price units.
- Zone variants: real OHLC body of the first Pure candle, or union of the first two same-direction Pure candle bodies.
- A retest requires a prior 0.5 ATR favorable departure and then a return to the zone within 300 M5 bars. Entry is at the near zone edge; stop is beyond the far edge by 0.1 ATR. Outcomes are checked for 0.5R, 1R, 1.5R and 2R over 48 bars; ambiguous same-bar events are stop-first.
- Reported expectancy is gross before spread, slippage, commission, swaps, and account-specific execution.

## Limitations and decision

- M5 XAUUSD only; no inference to other assets or timeframes.
- Dukascopy bid OHLCV; not Exness execution data.
- Tick volume is an activity proxy, not centralized traded volume or order-book depth.
- Fixed event-study entry/stop/target conventions are research operationalizations, not confirmed user execution rules.
- Overlapping episodes are conservatively clustered by 12-bar origin bins; residual serial dependence remains.
- Wilson intervals are naive binomial intervals and do not correct for serial dependence.
- All reported expectancy is gross before trading costs; no broker cost model is applied.
- No final holdout data used.
- Feature differences are descriptive, not causal or validated predictive evidence.

**Decision: no strategy approval.** The first candidate for deeper development is a zone originating from a Pure candle when the same-direction Pure run reaches at least three candles. Next steps are chronological subperiod tests, session/regime controls, stricter episode clustering, cost sensitivity, and independent feed validation. The final holdout must remain untouched until all definitions and candidates are frozen.
