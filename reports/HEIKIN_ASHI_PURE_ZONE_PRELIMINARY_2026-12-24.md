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

## Preliminary interpretation

- One-candle zones are negative at 1R before costs in both directions.
- Two-candle zones are near breakeven before costs: buy is slightly positive (+0.001 R) and sell is negative (-0.009 R); confidence intervals include 50% and there is no broker cost model. These are not evidence of a tradable edge.
- Within two-candle zones, higher-timeframe SMA alignment shows little or no improvement; the high tick-volume subgroup does not show a reliable uplift.
- A three-or-more Pure candle run and wider zones show modestly better raw hit rates in some subgroups, but subgroup mining is exploratory and needs independent validation.

## Outcome and execution assumptions

- Pure is defined on completed Heikin Ashi bars with zero corresponding wick within 1e-9 price units.
- Zone variants: real OHLC body of the first Pure candle, or union of the first two same-direction Pure candle bodies.
- A retest requires a prior 0.5 ATR favorable departure and then a return to the zone within 300 M5 bars. Entry is at the near zone edge; stop is beyond the far edge by 0.1 ATR. Outcomes are checked for 0.5R, 1R, 1.5R and 2R over 48 bars; ambiguous same-bar events are stop-first.
- Reported expectancy is gross before spread, slippage, commission, swaps, and account-specific execution. Wilson intervals are naive binomial intervals and do not correct for serial dependence.

## Limitations and decision

- M5 XAUUSD only; no inference to other assets or timeframes.
- Dukascopy bid OHLCV; not Exness execution data.
- Tick volume is an activity proxy, not centralized traded volume or order-book depth.
- Fixed event-study entry/stop/target conventions are research operationalizations, not confirmed user execution rules.
- Overlapping episodes are conservatively clustered by 12-bar origin bins.
- All reported expectancy is gross before spread, slippage, commission, swap, margin, or currency conversion; no broker cost model is applied.
- No final holdout data used.
- Feature group differences are descriptive, not causal or validated predictive evidence.

**Decision: no strategy approval.** The study is XAUUSD M5 only; it does not establish performance on other instruments or timeframes. Next step is robustness testing by chronological subperiod, time/session, market regime, retest count and stricter episode clustering, then an independent feed only after the existing feed consistency gate is satisfied. The final holdout must remain untouched until all definitions and candidates are frozen.
