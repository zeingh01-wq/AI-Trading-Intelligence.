# Heikin Ashi Pure — two-candle geometry follow-up

**Date:** 2026-12-25  
**Status:** Exploratory development-only analysis. Not an out-of-sample validation and not a live-trading recommendation.

## Purpose

The prior two-candle report compared total outcomes, Pure-run length, and zone width, but it did not isolate the geometry of candle 1 versus candle 2. This follow-up regenerates the two-candle event sample from the original Dukascopy XAUUSD M5 OHLCV source and adds candle-2-specific measurements.

## Data and reproducibility

- Source artifact: `xauusd-long-history-research`, GitHub Actions artifact ID `17507259628`, from run `50964873004`.
- Source file: `dukascopy_xauusd_m5_long.csv`, 1,142,228 rows.
- Development segment: first chronological 80%, 913,782 bars, 2010-01-01 through 2022-10-11 16:55 UTC.
- Reserved final 20% was not read into calculations.
- Pure definition, ATR(14), 0.5 ATR departure, first subsequent retest, 0.1 ATR stop buffer, 1R target, 48-bar outcome horizon, stop-first same-bar ordering, and 12-bar origin-bucket deduplication follow the existing study script.
- Reproduced two-candle counts exactly: 40,149 buy zones and 39,861 sell zones; 78,750 resolved outcomes in total. This matches the existing deep-dive report baseline.

## New candle-specific fields

For the first two real OHLC candles:
- Candle-2 body/range = absolute real body divided by the full high-low range.
- Candle-2 body expansion = candle-2 real-body size divided by candle-1 real-body size. Extreme ratios can occur when candle 1 has a near-zero body, so this is descriptive and not used as a decision rule.
- Body overlap = intersection of the two real candle bodies divided by their union.
- Directional close displacement = direction-adjusted difference between candle-2 close and candle-1 close, normalized by ATR.
- Candle-2 direction agreement = whether candle 2's real body direction matches the zone direction.

These are descriptive features available at the completion of candle 2. They are not causal explanations.

## Baseline reproduced

| Direction | Zones | Resolved | 1R success | Gross expectancy |
|---|---:|---:|---:|---:|
| Buy | 40,149 | 39,487 | 50.037% | +0.001R |
| Sell | 39,861 | 39,263 | 49.543% | -0.009R |
| Combined | 80,010 | 78,750 | 49.790% | -0.004R |

## Candle-2 geometry findings

### Candle-2 body/range ratio

The following fixed descriptive bands show how much of candle 2's full range is its real body.

| Direction / Pure run | Body/range band | Zones | Resolved | 1R success | Gross expectancy |
|---|---|---:|---:|---:|---:|
| Buy, run 1–2 | <=0.23 | 5,254 | 5,241 | 46.52% | -0.070R |
| Buy, run 1–2 | 0.23–0.45 | 4,593 | 4,576 | 48.54% | -0.029R |
| Buy, run 1–2 | 0.45–0.68 | 4,001 | 3,978 | 49.77% | -0.005R |
| Buy, run 1–2 | >0.68 | 2,832 | 2,803 | 48.23% | -0.035R |
| Buy, run 3+ | <=0.23 | 4,806 | 4,748 | 51.28% | +0.026R |
| Buy, run 3+ | 0.23–0.45 | 5,155 | 5,084 | 53.70% | +0.074R |
| Buy, run 3+ | 0.45–0.68 | 6,160 | 6,019 | 51.80% | +0.036R |
| Buy, run 3+ | >0.68 | 7,348 | 7,038 | 49.50% | -0.010R |
| Sell, run 1–2 | <=0.23 | 5,341 | 5,330 | 45.01% | -0.100R |
| Sell, run 1–2 | 0.23–0.45 | 4,719 | 4,697 | 47.90% | -0.042R |
| Sell, run 1–2 | 0.45–0.68 | 3,869 | 3,839 | 49.23% | -0.015R |
| Sell, run 1–2 | >0.68 | 2,804 | 2,780 | 47.12% | -0.058R |
| Sell, run 3+ | <=0.23 | 4,718 | 4,674 | 51.58% | +0.032R |
| Sell, run 3+ | 0.23–0.45 | 5,041 | 4,973 | 51.54% | +0.031R |
| Sell, run 3+ | 0.45–0.68 | 5,949 | 5,829 | 52.27% | +0.045R |
| Sell, run 3+ | >0.68 | 7,420 | 7,141 | 50.16% | +0.003R |

**Interpretation:** candle 2 with an extremely small body relative to its range is associated with weaker outcomes in the short Pure-run group. In the 3+ group, the middle body/range bands are descriptively stronger than the largest-body band. This is not consistent enough to adopt a universal candle-2 threshold.

### Directional close displacement

Direction-adjusted displacement is `zone_direction × (close_2 - close_1) / ATR`. Positive values mean candle 2 closes farther in the intended direction than candle 1.

| Direction / Pure run | Displacement band | Zones | Resolved | 1R success | Gross expectancy |
|---|---|---:|---:|---:|---:|
| Buy, run 1–2 | negative | 7,155 | 7,104 | 50.24% | +0.005R |
| Buy, run 1–2 | near zero | 4,894 | 4,884 | 46.58% | -0.068R |
| Buy, run 1–2 | moderate | 3,307 | 3,301 | 47.32% | -0.054R |
| Buy, run 1–2 | large | 1,324 | 1,309 | 44.69% | -0.106R |
| Buy, run 3+ | negative | 3,136 | 3,068 | 51.37% | +0.027R |
| Buy, run 3+ | near zero | 5,095 | 5,057 | 51.87% | +0.037R |
| Buy, run 3+ | moderate | 6,818 | 6,731 | 53.63% | +0.073R |
| Buy, run 3+ | large | 8,420 | 8,033 | 49.27% | -0.015R |
| Sell, run 1–2 | negative | 7,031 | 6,983 | 48.42% | -0.032R |
| Sell, run 1–2 | near zero | 5,021 | 5,011 | 44.80% | -0.104R |
| Sell, run 1–2 | moderate | 3,231 | 3,221 | 48.59% | -0.028R |
| Sell, run 1–2 | large | 1,450 | 1,431 | 45.98% | -0.080R |
| Sell, run 3+ | negative | 2,925 | 2,874 | 51.36% | +0.027R |
| Sell, run 3+ | near zero | 4,919 | 4,893 | 50.87% | +0.017R |
| Sell, run 3+ | moderate | 6,741 | 6,670 | 53.93% | +0.079R |
| Sell, run 3+ | large | 8,543 | 8,180 | 49.40% | -0.012R |

**Interpretation:** the moderate displacement band is the most consistent positive descriptive subgroup within 3+ runs for both directions. Very large displacement is weaker, which may indicate that excessive extension before the retest is not helpful. This must be checked against zone width, volatility, and the exact retest geometry before any rule is frozen.

### Body overlap and candle-2 direction

- Body overlap alone produced little separation for buys; for sells, high overlap (>~0.20 of the union) was weaker (48.18%, -0.036R) than near-zero overlap (50.12%, +0.002R).
- Candle-2 real-body direction agreement by itself was weak: buy 50.15% when aligned versus 49.81% when not; sell 49.98% versus 48.62%. It is not a strong standalone filter.
- The body-expansion ratio had no stable monotonic relationship and is vulnerable to tiny candle-1 denominators.

## Research decision

1. Keep two-candle zones in the research program; do not approve the raw two-candle setup.
2. Preserve buy and sell as separate hypotheses.
3. The next candidate grid should be small and pre-registered: Pure-run length (1–2 vs 3+), zone width (all existing bands), candle-2 body/range (all four fixed bands), and moderate versus non-moderate directional displacement. Do not select a winner from this same sample and call it validated.
4. Add block/episode uncertainty and chronological walk-forward evaluation; overlapping events mean naive binomial confidence is optimistic.
5. Fix retest execution sequencing using lower-timeframe/tick data or conservative assumptions, then apply realistic spread, commission, slippage and swap. The source is Dukascopy bid OHLCV, not Exness execution.
6. Keep the final 20% untouched until candidate definitions and costs are frozen.

**Conclusion:** the second candle does contain measurable information, but the effect is conditional on the Pure-run length and direction. The most repeatable clue in this exploratory sample is moderate directional close displacement within 3+ Pure runs—not a simple rule that candle 2 must be bigger or smaller. No live-trading edge is established.
