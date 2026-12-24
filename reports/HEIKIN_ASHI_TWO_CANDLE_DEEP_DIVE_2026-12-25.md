# Heikin Ashi Pure — two-candle zone deep dive

**Date:** 2026-12-25  
**Status:** Exploratory follow-up on the existing development artifact. Not an out-of-sample validation, not a live-trading recommendation, and not a strategy approval.

## 1. Dataset and scope

This analysis reads the existing `heikin-ashi-pure-zone-study` artifact from workflow run `51672388087` (artifact ID `17804150472`). The artifact contains 196,821 clustered zone records from Dukascopy XAUUSD bid M5 development data. The final 20% of the source history remains reserved and was not opened.

The two-candle subset contains:
- Buy: 40,149 zones (39,487 resolved; 662 unresolved).
- Sell: 39,861 zones (39,263 resolved; 598 unresolved).
- Total: 80,010 zones (78,750 resolved; 1,260 unresolved).

The zone is the union of the real OHLC bodies of the first two consecutive same-direction Pure candles. The event-study entry, stop, retest and 1R outcome conventions are inherited from the preliminary study; they are operational research rules, not confirmed user execution rules.

## 2. Baseline: two candles alone

| Direction | Zones | Resolved | 1R success | Gross expectancy at 1R |
|---|---:|---:|---:|---:|
| Buy | 40,149 | 39,487 | 50.037% | +0.001R |
| Sell | 39,861 | 39,263 | 49.543% | -0.009R |
| Combined | 80,010 | 78,750 | 49.790% | -0.004R |

The combined result is effectively flat before costs. Buy and sell should remain separate in later work; averaging them can hide directional differences.

## 3. Important split: length of the Pure run

The two-candle zone's result changes materially depending on whether the same-direction Pure sequence ends after two candles or continues to at least three.

| Pure run at origin | Zones | Resolved | 1R success | Gross expectancy |
|---|---:|---:|---:|---:|
| 1–2 candles | 33,413 | 33,244 | 47.648% | -0.047R |
| 3+ candles | 46,597 | 45,506 | 51.356% | +0.027R |

By direction:

| Direction | Run | Zones | 1R success | Gross expectancy |
|---|---|---:|---:|---:|
| Buy | 1–2 | 16,680 | 48.144% | -0.037R |
| Buy | 3+ | 23,469 | 51.409% | +0.028R |
| Sell | 1–2 | 16,733 | 47.152% | -0.057R |
| Sell | 3+ | 23,128 | 51.302% | +0.026R |

This is a meaningful descriptive split, but it is not proof that the third candle causes the improvement. It is a candidate condition to freeze and validate later.

## 4. Zone width relative to ATR

| Two-candle zone width | Zones | Resolved | 1R success | Gross expectancy |
|---|---:|---:|---:|---:|
| <0.50 ATR | 17,267 | 17,266 | 47.307% | -0.054R |
| 0.50–0.75 ATR | 14,602 | 14,594 | 53.097% | +0.062R |
| 0.75–1.00 ATR | 13,664 | 13,629 | 51.442% | +0.029R |
| 1.00–1.50 ATR | 18,458 | 18,302 | 49.743% | -0.005R |
| 1.50–2.00 ATR | 8,642 | 8,400 | 48.107% | -0.038R |
| >2.00 ATR | 7,377 | 6,559 | 47.827% | -0.043R |

The most interesting width band is 0.50–0.75 ATR, followed by 0.75–1.00 ATR. Very narrow and very wide zones were weaker under this event-study geometry.

## 5. Combined split: Pure-run length × zone width

| Pure run | Width | Zones | Resolved | 1R success | Gross expectancy |
|---|---|---:|---:|---:|---:|
| 1–2 | <0.50 ATR | 10,944 | 10,943 | 44.741% | -0.105R |
| 1–2 | 0.50–0.75 ATR | 7,615 | 7,610 | 51.235% | +0.025R |
| 1–2 | 0.75–1.00 ATR | 5,986 | 5,974 | 48.778% | -0.024R |
| 1–2 | >1.00 ATR | 8,868 | 8,717 | 47.390% | -0.052R |
| 3+ | <0.50 ATR | 6,323 | 6,323 | 51.748% | +0.035R |
| 3+ | 0.50–0.75 ATR | 6,987 | 6,984 | 55.126% | +0.103R |
| 3+ | 0.75–1.00 ATR | 7,678 | 7,655 | 53.521% | +0.070R |
| 3+ | >1.00 ATR | 25,609 | 24,544 | 49.507% | -0.010R |

The strongest observed subgroup is therefore: **two-candle body zone, same-direction Pure run of at least three candles, and zone width between 0.50 and 0.75 ATR**. It has 6,987 zones, 6,984 resolved, 55.126% 1R success and +0.103R gross expectancy. This is a discovery from many subgroup comparisons and is especially vulnerable to selection bias.

## 6. Other candidate filters checked

- SMA20/SMA50 directional alignment did not help: aligned zones were 49.179% (−0.016R), while not-aligned zones were 50.366% (+0.007R).
- High tick-volume activity (at least 1.5× the 20-bar mean) was only 50.152% (+0.003R), versus 49.718% (−0.006R) for normal/low activity. This is not a meaningful standalone filter.
- UTC hours 18–23 were weaker at 47.837% (−0.043R); the other broad six-hour groups were around 50%. This is exploratory and needs session-aware validation.
- Retests 6–48 bars after zone creation were modestly better than very fast retests, but the relationship is not monotonic. It must be tested without choosing the best delay window after seeing the data.
- Penetration-depth groups show a large gradient, but this field is mechanically linked to the retest bar's range and zone interaction. It is not yet safe to treat it as an independent predictive feature.

## 7. Stability across calendar years

For the combined candidate subgroup (run 3+ and width 0.50–1.00 ATR), annual resolved 1R success rates were above 50% in every calendar year represented in the development sample:
2010 53.7%, 2011 52.6%, 2012 54.0%, 2013 52.5%, 2014 54.7%, 2015 51.9%, 2016 54.0%, 2017 56.2%, 2018 55.6%, 2019 55.0%, 2020 56.2%, 2021 54.0%, 2022 54.8%.

This is a useful stability clue, not a clean holdout test: the subgroup was selected after looking at the same development history, and annual observations are not independent.

## 8. What this does and does not tell us

1. The overall two-candle setup is not a demonstrated edge: its combined 1R gross expectancy is approximately -0.004R before costs.
2. The two-candle zone should not be discarded. Its outcome is strongly differentiated by Pure-run length and normalized zone width.
3. The current leading research candidate is run 3+ with width 0.50–0.75 ATR, with 0.75–1.00 ATR as a secondary candidate.
4. A gross +0.103R expectancy can be erased by execution costs. The artifact has no Exness spread, commission, slippage, swap or contract-specific execution model.
5. The data is one instrument/feed/timeframe (Dukascopy XAUUSD bid M5). No conclusion transfers automatically to other assets or timeframes.
6. Confidence intervals in the original report are naive binomial intervals; serial dependence and residual overlap mean they overstate certainty.
7. The final 20% holdout remains untouched.

## 9. Next fixed research steps

Before opening the holdout:
- Re-run the two-candle analysis with a frozen, pre-registered candidate set; include all width bands rather than only the apparent winner.
- Add second-candle-specific geometry (body/range ratio, wick size, body expansion/contraction, close-to-close displacement) and first-vs-second candle comparisons. The current event CSV does not retain all these per-candle fields, so this requires regenerating zone-level rows from the source OHLC data.
- Rework retest execution to avoid treating the full retest bar's high/low as if the entry necessarily occurred before the bar's subsequent movement; use lower-timeframe/tick data or conservative sequencing.
- Add chronological walk-forward folds and block/episode-based uncertainty estimates.
- Apply realistic spread, commission, slippage and adverse-cost stress tests before any profitability claim.
- Freeze the rules and candidate selection, then evaluate once on the reserved holdout.

**Decision:** keep two-candle zones in the research programme. Do not approve them for live trading yet.
