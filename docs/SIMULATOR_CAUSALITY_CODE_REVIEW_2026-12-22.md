# Simulator and signal-causality code review — 2026-12-22

## Scope reviewed

Reviewed the current implementations of:
- `trading_intelligence/multi_timeframe.py`
- `trading_intelligence/multi_timeframe_walk_forward.py`
- `trading_intelligence/multi_timeframe_backtest.py`
- `trading_intelligence/hypotheses.py`
- `trading_intelligence/hypothesis_comparison.py`
- `trading_intelligence/timeframes.py`
- `trading_intelligence/metrics.py`
- related multi-timeframe and hypothesis tests.

## Findings that passed static inspection

1. **Higher-timeframe availability:** MTF decisions include only H4/H1/M15 bars whose close time is no later than the M5 decision close. The bisect boundary uses `decision_time - timeframe_interval`, consistent with candle-open timestamps.
2. **Signal timing:** Decisions are timestamped at the M5 candle close; the simulator consumes the prior candle's decision at the next M5 open.
3. **Pivot confirmation proxy:** The BOS/CHOCH proxy only uses pivots with right-side confirmation candles completed before the signal candle.
4. **Volume windows:** Relative-volume rules use prior bars for the average; current bar volume is available at signal close.
5. **Walk-forward boundaries:** Test folds are sequential and non-overlapping; each fold starts flat and does not execute its last warmup signal.
6. **Execution handling:** The simulator models both long and short paths, stop-first OHLC ambiguity, adverse gap fills, same-entry-bar stop/target checks, explicit spread/slippage, and final liquidation for comparable realized trade statistics.
7. **Feed resampling:** M15/H1/H4 candles are derived from M5; incomplete or non-contiguous target buckets are discarded rather than forward-filled.

These are code-inspection findings, not proof of correctness across every possible input. Existing Python tests passed on commit `d702614ceac7c00633676b3479e419ab974165ff`.

## Limitations that remain open

1. **Cash-capped sizing is not broker margin sizing.** Quantity is capped at cash / entry notional. Leverage, margin calls, stop-out, contract tick value and account-currency conversion are not simulated by this engine. The nominal risk_fraction is therefore not a statement of actual broker risk.
2. **Fixed friction assumptions are not historical Exness execution.** Historical variable bid/ask spread, slippage, swaps, financing and execution latency are not available in this run.
3. **No calendar-backed feed validation yet.** Mechanical timestamp gaps have not been reconciled against a verified Dukascopy XAUUSD session/holiday calendar.
4. **Per-school coverage is incomplete.** The 12 M5 rules are proxies in four families; they are not a full implementation of the user's complete 15-school library and are not each tested through H4/H1/M15/M5.
5. **Statistical confirmation is not complete.** No candidate has passed chronological candidate-specific OOS validation plus a single frozen holdout evaluation and the predeclared bootstrap acceptance gate.
6. **Some diagnostics remain descriptive.** Fold mean/median returns are not a compounded equity series; benchmark buy-and-hold is not cost-adjusted; Sharpe annualization depends on a chosen bar-frequency assumption.

## Decision

- No confirmed look-ahead defect was found in the reviewed MTF decision path by static inspection.
- No code change is made solely to improve historical results.
- Do not open the reserved final 20%, enable paper trading, or authorize live trading.
- Next engineering work should focus on broker-independent accounting/risk diagnostics, a verified session calendar, and complete strategy specifications before more performance claims.
