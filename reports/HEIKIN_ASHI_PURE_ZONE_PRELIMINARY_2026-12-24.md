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

## Most interesting exploratory subgroup

When the zone is formed from the first two consecutive Pure candle bodies, but the originating run continues for at least three same-direction Pure candles:

| Direction | Zones | 1R success | Gross expectancy |
|---|---:|---:|---:|
| Buy | 23,469 | 51.41% | +0.028 R |
| Sell | 23,128 | 51.30% | +0.026 R |

Naive Wilson intervals are 50.76%–52.06% for buy and 50.65%–51.95% for sell. This is a candidate for further testing, not proof of an edge: the expectancy is small, gross before costs, and the intervals do not account for clustered market episodes. It must survive chronological subperiod and independent validation tests.

## Preliminary interpretation

- One-candle zones are negative at 1R before costs in both directions.
- Two-candle zones overall are near breakeven before costs, not sufficiently strong to trade.
- The three-plus consecutive Pure run is the clearest early differentiator inside the two-candle-zone sample. This is exploratory and may be a regime or overlap effect.
- Higher-timeframe SMA alignment shows little or no improvement inside two-candle zones; the high tick-volume subgroup does not show a reliable uplift.
- Wider zones have slightly better 1R hit rates in some subgroups, but this relationship needs controls for zone size, volatility and reward/risk geometry.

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

**Decision: no strategy approval.** The only candidate worth deeper development at this stage is the two-candle zone plus a run of at least three consecutive Pure candles. Next steps are chronological subperiod tests, regime/session controls, stricter event clustering, cost sensitivity, and independent feed validation. The final holdout must remain untouched until all definitions and candidates are frozen.
