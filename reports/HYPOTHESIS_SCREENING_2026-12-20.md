# Fifteen-hypothesis XAUUSD screening — 2026-12-20

## Overall conclusion

**Data caveat:** This initial screening used the GetData public sample. A later matched-window audit found large, time-varying price-level differences versus Dukascopy bid data. Treat this report as a screening of that one source only; do not combine it with the Dukascopy series. See `DUKASCOPY_CROSSCHECK_2026-12-20.md`.

**No candidate in this initial research run demonstrated a robust positive edge. Do not use any of these results for live trading.**

The test uses one third-party six-month M5 sample. Twelve rule-based hypotheses were screened over the full sample under common costs. Three logistic ML candidates were evaluated with five chronological folds. The multi-timeframe baseline was also evaluated in five frozen-rule folds.

## Shared data

- GetData public XAUUSD M5 sample, declared MIT license; attribution: GetData.
- 35,954 M5 bars, 2026-03-26 through 2026-09-25.
- M15/H1/H4 derived from complete contiguous M5 buckets.
- Tick volume only; not exchange volume or order-book data.
- Base costs: 0.05% fee per side, 2 bps spread, 1 bp slippage per side.
- Initial equity USD 10,000; 1% risk fraction; 0.5% stop; 1% target.
- All signals execute no earlier than the next M5 open. SMA/RSI bearish signals are treated as EXIT-only, not as opening shorts.

## Twelve rule-based hypotheses — full-sample screening

| Hypothesis | Closed trades | Return | Max drawdown | Win rate | Profit factor |
|---|---:|---:|---:|---:|---:|
| Wyckoff spring/upthrust | 718 | -69.513% | 69.929% | 40.4% | 0.446 |
| Wyckoff SOS/SOW | 377 | -28.788% | 29.704% | 36.1% | 0.739 |
| Wyckoff secondary-test proxy | 959 | -73.790% | 74.467% | 30.0% | 0.395 |
| SMC/ICT liquidity sweep | 1,198 | -84.738% | 84.840% | 39.7% | 0.395 |
| SMC/ICT displacement/FVG | 232 | -29.450% | 30.736% | 29.7% | 0.619 |
| SMC/ICT BOS/CHOCH pivot proxy | 1,019 | -72.341% | 72.400% | 26.4% | 0.507 |
| Tick-volume VWAP reclaim | 2,312 | -95.611% | 95.649% | 14.1% | 0.275 |
| Relative tick-volume breakout | 375 | -35.553% | 38.047% | 32.8% | 0.685 |
| Tick-volume POC proxy reversion | 1,881 | -92.798% | 92.813% | 14.9% | 0.309 |
| Quantitative SMA crossover | 705 | -63.166% | 63.383% | 22.6% | 0.414 |
| Quantitative RSI reversion | 313 | -41.339% | 43.486% | 39.6% | 0.542 |
| Quantitative prior-range breakout | 881 | -68.568% | 68.948% | 27.7% | 0.565 |

These are exploratory full-sample screens, not out-of-sample rankings. High trade counts and large losses indicate that these raw triggers are not ready for use; do not select the least-bad candidate as a winner.

## Three ML candidates — five-fold chronological walk-forward

| ML candidate | Mean fold return | Median fold return | Positive folds | Closed trades | Mean max drawdown |
|---|---:|---:|---:|---:|---:|
| Logistic momentum | -8.021% | -8.515% | 0/5 | 282 | 9.473% |
| Logistic mean reversion | -9.134% | -7.883% | 0/5 | 312 | 10.768% |
| Logistic volatility filter | -10.029% | -10.098% | 0/5 | 353 | 10.913% |

Each ML model was retrained per fold. Feature scaling and training labels used training rows only; labels' future horizon remained inside the training window. These results are negative on this sample. They do not justify adding an ML ensemble.

## Multi-timeframe baseline — five-fold walk-forward

The H4/H1 SMA trend + M15 breakout + M5 crossover baseline returned:
- Mean test return: -0.217%.
- Median test return: -0.367%.
- Positive folds: 1/5.
- Closed trades: 9 total.
- Mean fold maximum drawdown: 1.083%.

The small trade count makes this weak evidence, but it does not show a positive edge.

## Research decision

1. Keep all 15 candidates independent; do not combine them into a voting model.
2. Reject the current default parameterizations as live-ready.
3. Improve signal definitions and add realistic broker-specific contract/cost handling before retesting.
4. Validate on a second independent XAUUSD source and a longer historical window.
5. Reserve a final untouched chronological holdout.
6. Only after repeatable positive net results should paper trading be considered.

Market Profile and SMC/ICT/Wyckoff implementations are OHLC/tick-volume proxies, not proof of institutional order flow. The simulator still omits contract size, tick value, leverage, margin calls, swap, variable spread, partial fills, and market impact.
