# Heikin Ashi Two-Opening Zone Retest Study — 2026-12-25

## Status and decision

**Exploratory development-only study. Not live-approved.** The user's exact two-Pure-candle opening-zone retest rules were operationalized below and tested on Dukascopy XAUUSD bid M5 data. The tested baseline did **not** show positive expectancy under the user's close-confirmed invalidation rule, before costs. This is not a final verdict on the idea because the visual "after accumulation, at a top/bottom" condition has not yet been frozen as an objective rule.

## Data and holdout

- Instrument/feed/timeframe: XAUUSD, Dukascopy bid OHLCV, M5, UTC.
- Full source: 1,142,228 bars, 2010-01-01 through 2025-12-31.
- Development slice used: first chronological 80%, 913,782 bars, 2010-01-01 through 2022-10-11 16:55 UTC.
- Final 20% beginning 2022-10-11 17:00 UTC was not evaluated.
- No Exness spread, commission, slippage, swap, or fill model was applied.

## Operationalized rules

1. Standard Heikin Ashi values are computed from completed OHLC bars. Pure bearish/bullish requires the corresponding HA wick to be zero within 1e-9 price units.
2. A zone is the interval between the **HA Open** values of the first two consecutive same-direction Pure candles in a run. This assumes the user means the Heikin Ashi chart's Open values, not the underlying raw-market Open values.
3. The first pair in a run is used. Price must first move away in the favorable direction by at least 0.25 ATR(14), then return within 1,000 M5 bars.
4. The first return/contact is evaluated. Base near-miss tolerance is $0.02; sensitivities used $0.01 and $0.05. A sell return is eligible only if its completed candle closes at or below the zone's upper boundary; buy is mirrored.
5. Entry is the next underlying-market candle Open after the completed retest candle.
6. The stop condition is a completed underlying-market candle close beyond the far zone boundary. The simulated exit is that candle's Close. For sells this is a close above the upper boundary; for buys, a close below the lower boundary.
7. Initial R is the distance from entry to the far zone boundary. Candidate targets are 0.5R, 1R, 1.5R, and 2R. If target and stop are both possible in the same OHLC bar, stop is assumed first.
8. Outcome horizon is 288 bars (24 hours) after entry. Unresolved trades are reported separately.
9. To reduce repeated overlapping detections, at most one event per direction per 12-bar origin bucket is retained. Results are still not statistically independent.

## Main sample

- Raw first-return candidates: 101,200.
- After 12-bar origin clustering: 83,903.
- Valid entries after the close condition and positive initial risk: 63,040 (31,661 buy; 31,379 sell).
- About 24.9% of clustered first-return candidates were rejected because the retest candle closed beyond the zone or entry risk was not positive.

## Target outcomes and realized expectancy

Expectancy includes +target R for target hits and the actual R loss measured at the Close of the first candle that confirms a stop. It is gross before trading costs.

| Side | Target | Target hit before stop | Mean realized R | Profit factor |
|---|---:|---:|---:|---:|
| Buy | 0.5R | 70.97% | -1.020 | 0.258 |
| Buy | 1.0R | 61.83% | -0.912 | 0.404 |
| Buy | 1.5R | 54.51% | -0.846 | 0.492 |
| Buy | 2.0R | 48.64% | -0.803 | 0.548 |
| Sell | 0.5R | 70.96% | -0.992 | 0.263 |
| Sell | 1.0R | 62.09% | -0.877 | 0.415 |
| Sell | 1.5R | 54.99% | -0.799 | 0.508 |
| Sell | 2.0R | 49.53% | -0.734 | 0.574 |

At 1R, median stop loss was approximately -1.57R buy and -1.56R sell, while mean stop loss was much worse (-4.01R buy, -3.95R sell) because some close-confirmed exits occurred far beyond the zone. Very small initial risks amplify these R-multiples. Even after excluding trades with initial risk below $0.20, mean 1R expectancy remained slightly negative (about -0.07R buy and -0.08R sell), before costs.

## Maximum favorable excursion after entry

Measured in XAUUSD price dollars, before stop or 2R outcome resolution:

| Percentile | Buy favorable move | Sell favorable move |
|---|---:|---:|
| 10th | $0.070 | $0.071 |
| 25th | $0.261 | $0.260 |
| 50th | $0.700 | $0.687 |
| 75th | $1.500 | $1.432 |
| 90th | $2.745 | $2.612 |
| 95th | $3.908 | $3.723 |

These are maximum favorable excursions, not guaranteed take-profit amounts.

## Retest timing

From the first Pure candle to first return, median delay was 5 M5 bars for both sides. Approximately 92% of valid entries retested within 100 bars, 95.5% within 200 bars, and 97% within 300 bars. The 90th percentile was about 69 bars for sells and 74 for buys.

## Retest-type breakdown at 1R

Categories use a $0.01 boundary tolerance for distinguishing a far-edge touch from a meaningful penetration.

| Side | Retest type | Valid entries | 1R hit rate | Mean realized R |
|---|---|---:|---:|---:|
| Buy | Near miss | 1,964 | 60.64% | -0.091 |
| Buy | Near edge only | 19,891 | 62.24% | -0.207 |
| Buy | Far edge touch | 888 | 60.25% | -4.103 |
| Buy | Penetrated then recovered | 8,918 | 61.33% | -2.350 |
| Sell | Near miss | 1,952 | 61.48% | -0.052 |
| Sell | Near edge only | 19,770 | 62.15% | -0.248 |
| Sell | Far edge touch | 914 | 65.65% | -1.205 |
| Sell | Penetrated then recovered | 8,743 | 61.71% | -2.449 |

Deep penetration followed by recovery had materially worse realized expectancy, largely because the close-confirmed stop can create large losses. The near-miss subset is much smaller and remains negative at 1R; its small positive sell expectancy at 2R (+0.016R) is exploratory and not evidence of a reliable edge.

## Sensitivity checks

Departure distance was varied across 0.25, 0.5, and 1.0 ATR; near-miss tolerance across $0.01, $0.02, and $0.05. Every tested buy/sell combination remained negative at 1R. Across this grid, mean realized expectancy ranged approximately:
- Buy: -0.954R to -0.837R.
- Sell: -1.158R to -0.789R.

The result is therefore not explained only by the exact base departure/tolerance choices.

## Accumulation and top/bottom context

The user's visual condition "after accumulation, at a top or bottom" has **not** been applied as a hard eligibility filter because it needs a reproducible definition. As a first descriptive proxy, prior-20-bar range/ATR quartiles and distance to the prior 20-bar extreme were inspected. No stable, positive expectancy emerged from these simple proxies. They are not substitutes for the user's actual accumulation definition.

## Interpretation

1. The raw idea does produce many retests and favorable excursions; the median favorable move was around $0.69–$0.70.
2. A high target-hit percentage does not translate into positive expectancy under a close-confirmed stop, because stop exits can be substantially larger than the nominal entry-to-zone risk.
3. Deep penetration/recovery is the clearest weak subgroup in this operationalization.
4. Buy and sell results are broadly similar; neither side has a robust edge here.
5. Costs would worsen the already-negative gross results.
6. No parameter or filter is approved from this exploratory sample. The final 20% holdout remains untouched.

## Next research steps

1. Freeze the user's exact accumulation and swing-high/swing-low definitions.
2. Confirm whether the two zone prices are Heikin Ashi Opens or raw OHLC Opens.
3. Test a separate stop-management family: close-confirmed exit as baseline versus a predeclared hard maximum-loss cap and structural/ATR alternatives. Keep these as separate strategies.
4. Re-test retest categories, especially near-edge-only versus deep penetration, on chronological folds.
5. Add broker-specific spread/commission/slippage only after confirming Exness symbol specifications; do not assume Dukascopy bid prices are executable fills.
6. Freeze all choices before opening the final 20% holdout.

**Decision:** the exact baseline operationalization is not profitable in this development-only test. Continue research only as a hypothesis; do not use it live based on these results.
