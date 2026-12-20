# XAUUSD cross-feed audit — 2026-12-20

## Result: feeds are not interchangeable

The matched-window comparison found a large, time-varying price-level discrepancy between the GetData public sample and Dukascopy's public bid feed. The series have a high correlation, but their price levels do not agree closely enough to pool or concatenate.

| Check | Result |
|---|---:|
| Common exact UTC M5 timestamps | 35,874 |
| GetData bars | 35,954 |
| Dukascopy bars | 35,976 |
| GetData overlap coverage | 99.777% |
| Dukascopy overlap coverage | 99.716% |
| Close-price correlation | 0.99610 |
| Mean absolute close difference | $25.439 |
| Median absolute close difference | $14.875 |
| Median absolute difference as % of GetData close | 0.3405% |
| Project consistency check (threshold 0.1%) | **MISMATCH_DO_NOT_MERGE** |
| Maximum absolute close difference | $105.61 |
| Mean signed difference (Dukascopy − GetData) | -$21.255 |
| Median signed difference | -$13.305 |

The discrepancy is not a constant spread offset. Monthly mean signed differences were:

| Month | Mean Dukascopy − GetData |
|---|---:|
| 2026-03 | -$91.49 |
| 2026-04 | -$54.23 |
| 2026-05 | -$45.21 |
| 2026-06 | -$2.41 |
| 2026-07 | -$1.16 |
| 2026-08 | -$11.69 |
| 2026-09 | -$0.19 |

At the first common timestamp, GetData closed at 4612.68 while Dukascopy bid closed at 4523.225 (difference -89.455). Near the end of the sample, the difference was around one dollar or less.

Possible explanations include different price-side conventions, source/feed transformations, contract definitions, or a data issue. The audit does not establish which explanation is correct. Until resolved, **do not merge, concatenate, or treat the two feeds as the same price series**. The high correlation is not enough to validate the price levels.

## Frozen research rerun on Dukascopy bid data

The same 2026-03-26 through 2026-09-26 window was downloaded directly from Dukascopy using the open-source `dukascopy-node@1.52.0` downloader. The run used bid candles and fixed assumed execution costs; it did not use GetData candles for strategy calculations.

### Multi-timeframe baseline

- 35,976 M5 bars; 11,992 resampled M15; 2,997 H1; 651 H4.
- Full-sample net return: **-1.569%**.
- Maximum drawdown: **3.580%**.
- Closed trades: **17**.
- Profit factor: **0.770**.
- Five-fold frozen walk-forward mean return: **-0.161%**.
- Median fold return: **-0.620%**.
- Positive folds: **2/5**.
- Closed trades across folds: **11**.

### Rule-based and ML candidates

All twelve rule-based candidates remained negative under the same base cost assumptions on this Dukascopy sample. Each is an independent M5 trigger; this is a full-sample screen, not an out-of-sample ranking.

| Rule-based hypothesis | Closed trades | Return | Max drawdown | Profit factor |
|---|---:|---:|---:|---:|
| Wyckoff spring/upthrust | 669 | -67.450% | 67.585% | 0.450 |
| Wyckoff SOS/SOW | 330 | -26.191% | 26.995% | 0.742 |
| Wyckoff secondary-test proxy | 868 | -68.997% | 70.334% | 0.412 |
| SMC/ICT liquidity sweep | 1,191 | -83.839% | 83.924% | 0.404 |
| SMC/ICT displacement/FVG | 233 | -29.106% | 30.711% | 0.619 |
| SMC/ICT BOS/CHOCH pivot proxy | 1,033 | -74.287% | 74.287% | 0.490 |
| Tick-volume VWAP reclaim | 2,321 | -95.762% | 95.777% | 0.288 |
| Relative tick-volume breakout | 284 | -23.345% | 25.235% | 0.738 |
| Tick-volume POC proxy reversion | 1,920 | -94.897% | 94.913% | 0.257 |
| Quantitative SMA crossover | 711 | -63.473% | 63.642% | 0.416 |
| Quantitative RSI reversion | 306 | -39.185% | 41.652% | 0.562 |
| Quantitative prior-range breakout | 885 | -70.554% | 71.078% | 0.552 |

The three ML candidates also had negative mean walk-forward returns and zero positive folds:

| ML candidate | Mean fold return | Positive folds | Closed trades |
|---|---:|---:|---:|
| Logistic momentum | -10.284% | 0/5 | 338 |
| Logistic mean reversion | -9.818% | 0/5 | 360 |
| Logistic volatility filter | -9.480% | 0/5 | 318 |

The rule-based and ML candidate tables are retained in the GitHub Actions artifact for this run.

## Research decision

1. Quarantine GetData and Dukascopy as separate datasets; do not pool them.
2. Treat Dukascopy bid history as the current reference feed for the next research stage, while retaining its limitations.
3. Obtain a third clearly specified source or broker export to investigate the large early-window discrepancy.
4. Do not optimize parameters on this short sample to force positive results.
5. No candidate has passed the evidence gate for paper or live trading.

The direct Dukascopy download is a public bid-side feed. The downloader software is MIT-licensed; that does not imply the market data itself is MIT-licensed. The simulator still approximates spread/ask execution and omits broker contract size, tick value, leverage, margin, swaps, variable spread, partial fills, and market impact.
