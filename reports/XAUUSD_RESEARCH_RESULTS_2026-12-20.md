# XAUUSD Research Results — 2026-12-20

## Executive result

The latest automated research run completed successfully, but **no tested strategy has demonstrated a reliable positive out-of-sample edge**. The project remains research-only. Do not use these results for live trading.

The artifacts were generated from commit `278d5f519e1ffd102ad3c9f88cd30bd878c3ede6` by the GitHub Actions workflows:
- Python tests: success
- XAUUSD public-sample research: success
- Dukascopy cross-feed validation: success

## Public GetData sample

- Instrument: XAUUSD, M5 source bars.
- Window: 2026-03-26 through 2026-09-25 UTC.
- M5 bars: 35,954.
- Derived bars: 11,978 M15; 2,974 H1; 651 H4.
- This is a short public sample, not full market history and not an Exness execution feed.

### Baseline multi-timeframe strategy

At the configured base costs (fee rate 0.05%, spread 2 bps, slippage 1 bp):
- Return: -0.9567%.
- Maximum drawdown: 3.8121%.
- Closed trades: 16.
- Profit factor: 0.8465.
- Expectancy: -5.98 per trade (backtest account units).
- Win rate: 37.5%.
- Buy-and-hold benchmark: -7.1091% (benchmark excludes trading costs); no-trade: 0%.

Cost sensitivity, with decisions held fixed:
- Low-cost scenario: +0.1583%, PF 1.0285, 16 trades.
- Base-cost scenario: -0.9567%, PF 0.8465, 16 trades.
- High-cost scenario: -2.9176%, PF 0.6063, 16 trades.

The five-fold chronological walk-forward result:
- Mean test return: -0.2169%.
- Median test return: -0.3669%.
- Positive folds: 1 of 5.
- Closed trades: 9 total.
- Mean maximum drawdown: 1.0829%.

The low number of trades makes these estimates highly uncertain. A better result than buy-and-hold in a falling sample does not establish a tradable edge.

### Rule-based hypotheses

Twelve separately evaluated rule hypotheses were present in this run: three Wyckoff, three SMC/ICT, three volume/market-profile proxies, and three quantitative rules. All twelve had negative full-sample returns under the common configured assumptions. These are exploratory full-sample screens, not untouched out-of-sample proof and not a ranking suitable for selecting a winner.

### Machine-learning hypotheses

Five-fold walk-forward aggregate:
- Momentum logistic: mean return -8.0460%, 0/5 positive folds, 284 trades, mean max drawdown 9.4730%.
- Mean-reversion logistic: mean return -9.1714%, 0/5 positive folds, 315 trades, mean max drawdown 10.7676%.
- Volatility-regime logistic: mean return -9.3013%, 0/5 positive folds, 312 trades, mean max drawdown 9.8837%.

No ML hypothesis passed the current research screen.

## Independent Dukascopy feed check

The comparison used 35,874 exact common UTC M5 candle-open timestamps:
- Close-price correlation: 0.99610.
- Median absolute close difference: $14.875.
- Median absolute difference as a percentage of GetData close: 0.34053%.
- Configured gate: 0.1%.
- Result: `MISMATCH_DO_NOT_MERGE`.

The monthly signed difference (Dukascopy bid minus GetData close) changes materially over the sample: median difference was approximately -$94.10 in March, -$68.20 in April, -$56.35 in May, -$13.70 in June, -$0.84 in July, -$14.81 in August, and -$0.18 in September. This time-varying divergence is not explained by a simple constant offset. The feeds must not be pooled or merged. Each feed remains a separate research dataset pending provenance and price-series investigation.

Dukascopy-only MTF baseline:
- Full-sample return: -1.5694%.
- Maximum drawdown: 3.5805%.
- Closed trades: 17.
- Profit factor: 0.7698.
- Expectancy: -9.23 per trade.
- Walk-forward mean test return: -0.1612%; median -0.6201%; 2/5 positive folds; 11 trades total.

Dukascopy ML walk-forward:
- Momentum: -10.3216% mean return; 0/5 positive folds.
- Mean reversion: -9.8814%; 0/5 positive folds.
- Volatility regime: -9.5174%; 0/5 positive folds.

The Dukascopy feed is bid-side. Fixed spread/slippage assumptions are approximations, not historical Exness Standard fills.

## Data-quality caveat: gaps

The current generic M5 gap counter reports 16,969 estimated missing five-minute intervals for GetData and 16,980 for Dukascopy across the calendar window. These counts include ordinary market closures and session breaks; they are **not proof of missing tradable bars**. A venue/session calendar is needed before classifying any gap as a data outage. The report deliberately does not label all elapsed intervals as bad data.

## Research decisions

1. Keep GetData and Dukascopy completely separate. The automated gate correctly blocks cross-feed pooling.
2. Do not promote the current MTF, rule-based, or ML strategies to paper/live trading based on these results.
3. Do not optimize filters against the same six-month sample. First resolve source provenance and build session-aware data-quality diagnostics.
4. Expand the historical sample and independently verify instrument specifications, bid/ask spread, tick value, lot step, swaps, and account-currency assumptions before any broker-calibrated simulation.
5. Keep BUY/SELL/WAIT as research decisions only. WAIT remains valid; no trade is preferable to manufacturing a signal.

## Limitations

The sample is short; price feeds disagree; volume is tick volume rather than centralized traded volume; fixed costs do not reproduce variable broker spreads; the simulator does not fully model financing, margin, liquidity, market impact, or all execution conditions. No result here is a forecast or a promise of profit.
