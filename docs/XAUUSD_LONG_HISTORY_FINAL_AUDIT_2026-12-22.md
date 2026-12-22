# XAUUSD Long-History Run 15 — Final Audit (2026-12-22)

## Execution status

- Workflow: XAUUSD long-history walk-forward research
- Run: 50964873004
- Commit: 3e01379ed25e205b6d9b274a874afc08aa1b9190
- Workflow conclusion: success
- Job: long-history, all 10 substantive steps completed successfully, including the frozen walk-forward, independent 12-rule screen, and artifact upload.
- Artifact: xauusd-long-history-research, ID 17507259628
- Artifact SHA-256: 334cf39746ac9c46537028cb4647f20c1134d5f0de6db968fcf329bd0c6bfcaa
- Python tests on the same code commit: run 50964872944, completed successfully (previously verified in Actions).

A successful workflow means the research pipeline completed. It does not mean any strategy passed.

## Data and holdout protection

- Instrument: XAUUSD
- Source: Dukascopy public historical bid-side M5 candles, UTC, candle-open timestamps
- Total: 1,142,228 M5 bars, 2010-01-01 through 2025-12-31
- Development: 913,782 bars, 2010-01-01 through 2022-10-11 16:55 UTC
- Reserved final holdout: 228,446 bars, 2022-10-11 17:00 UTC through 2025-12-31 21:55 UTC
- Holdout status: RESERVED_NOT_EVALUATED. It was not used for screening, tuning, selection, or reporting performance.
- Source-data SHA-256: 209b8e58b9dfdefe6afd5a3d17044b1edd267827089166157e0ec6330f4e5958.

The data scan reports 4,054 mechanical gaps and 540,820 theoretical missing bars. These are not classified as data defects: session closures, holidays, daylight-saving changes, and provider conventions have not yet been verified against an authoritative calendar.

## Frozen multi-timeframe baseline

Frozen rule: H4/H1 SMA trend + M15 prior-range breakout + M5 fresh SMA crossover. Signals are evaluated on completed M5 candles and executed at the next M5 open. Twenty chronological, non-overlapping development test folds were run without parameter search.

| Cost scenario | Mean fold return | Median fold return | Positive folds | Closed trades | Mean max drawdown |
|---|---:|---:|---:|---:|---:|
| Base: 2 bps spread + 1 bps slippage | -0.354% | -0.370% | 8/20 | 251 | 2.997% |
| 1.5x costs | -0.629% | -0.535% | 8/20 | 251 | 3.057% |
| 2x costs | -0.829% | -1.171% | 6/20 | 251 | 3.112% |

Descriptive full-development-period result at base costs: -11.156% return, 13.267% maximum drawdown, 295 closed trades, profit factor 0.887, and negative expectancy per trade. This full-period statistic is descriptive and does not replace the fold results.

The frozen baseline fails the positive-expectancy / consistency requirements. It is not a candidate for paper or live execution.

## Independent 12-rule development screen

The separate screen evaluated 12 coded rule proxies over the development period only. It was explicitly marked SCREEN_ONLY, not chronological OOS validation, and no candidate selection or holdout access was allowed.

At base costs, every proxy had negative total return, negative expectancy, and profit factor below 1:

| Proxy | Closed trades | Total return | Profit factor |
|---|---:|---:|---:|
| Wyckoff spring/upthrust | 13,681 | -99.14% | 0.844 |
| Wyckoff SOS/SOW | 7,085 | -98.42% | 0.728 |
| Wyckoff secondary-test proxy | 45,894 | approximately -100% | 0.593 |
| SMC liquidity-sweep proxy | 23,138 | -99.90% | 0.838 |
| SMC displacement/FVG proxy | 5,128 | -83.59% | 0.876 |
| SMC BOS/CHOCH proxy | 24,487 | approximately -100% | 0.579 |
| Tick-volume VWAP reclaim | 60,597 | approximately -100% | 0.416 |
| Relative tick-volume breakout | 6,920 | -95.55% | 0.763 |
| Tick-volume close-bin POC reversion proxy | 48,207 | approximately -100% | 0.466 |
| Quant SMA crossover | 18,718 | -99.97% | 0.626 |
| Quant RSI reversion | 5,394 | -84.37% | 0.881 |
| Quant breakout | 19,179 | approximately -100% | 0.639 |

All 12 proxies remained negative under the 1.5x and 2x cost scenarios; profit factors declined further. These are simplified coded proxies, not complete implementations of every named trading school. The result rejects these implementations under this setup; it does not disprove the broader schools or all possible formulations.

## Accounting and simulator review

Static review confirmed:
- Broker-specific simulation requires explicit contract/tick/lot inputs.
- Entry and exit fills apply adverse half-spread plus slippage.
- Entry and exit commissions are charged once each; open equity is marked at estimated liquidation value.
- Position sizing rounds down to lot step and includes estimated stop distance plus round-trip costs.

Material limitations remain:
- No verified Exness account currency, tick-value conversion, margin/leverage, margin-call or stop-out model, or historical variable spread/execution series.
- The broker-specific simulator does not enforce account margin affordability.
- Its per-trade return percentage uses net PnL divided by the risk budget; generic simulators use a different denominator. Do not compare these fields across engines without normalization.
- OHLC execution cannot reproduce intrabar path, queueing, latency, partial fills, or broker rejections.
- The mechanical gap scan lacks a verified session calendar.

No speculative accounting patch was made: a correct broker-calibrated margin model requires verified broker/account inputs. The current broker-specific path remains research-only.

## Final decision

- Workflow: COMPLETED_SUCCESSFULLY.
- Frozen MTF baseline: FAILED development walk-forward evidence.
- 12 proxy screen: all 12 failed the base-cost screen.
- Final holdout: untouched and reserved.
- Candidate approval: NONE.
- Paper/live authorization: NONE.
- No claim of profitability is supported.

## Next controlled work

1. Preserve the holdout and freeze the negative findings.
2. Verify the source session calendar and data provenance before interpreting mechanical gaps.
3. Normalize trade-return metric definitions across simulator engines and add explicit regression tests.
4. Obtain authoritative Exness symbol/account specifications before implementing margin and currency conversion.
5. Only after those foundations are verified, implement remaining strategy-school specifications independently. Do not invent missing school names or treat proxies as full coverage.
6. Any redesigned candidate must pass its own chronological walk-forward and frozen cost tests before the untouched holdout is evaluated once.
