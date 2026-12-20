# Rolling walk-forward out-of-sample evaluation

`evaluate_walk_forward` runs each registered strategy over consecutive chronological test windows. All strategies use identical execution costs and risk settings within each fold. It reports each fold's timestamps, performance diagnostics, trades, and equity curve, plus mean/median test return, positive-fold count, total closed trades, and mean maximum drawdown.

## Important boundaries

- Strategy parameters are explicit frozen inputs. This runner does not optimize parameters on training or test data.
- Signals are generated in chronological order from the full series; each signal function is causal and uses only the current or earlier completed candles.
- The immediately preceding candle is included as execution context so a signal confirmed at its close can be executed at the first test candle's open. Its context equity point is excluded from the returned test equity curve.
- Each fold starts with the same initial cash; fold returns are not compounded into a single investor equity curve. Each fold also includes per-regime trade attribution using the causal regime labels available through that fold's test end. The full past prefix is retained only for classifier warm-up; only trades from the current fold are attributed. Attribution does not filter trades or change signals. Regime counts below the configured minimum are explicitly marked insufficient_sample.
- Overlapping test folds are possible when step_size is smaller than test_size; prefer step_size equal to test_size for independent non-overlapping test windows.
- A final untouched holdout is still required after research choices are frozen. Per-regime fold diagnostics are descriptive only: small counts, repeated fold overlap, and changing market conditions prevent causal claims that a regime is intrinsically profitable.

This is a software evaluation framework, not proof of profitability. Synthetic test data verifies mechanics only. Real XAUUSD OHLC data, correct timezone/session handling, realistic spread/commission/swaps, instrument contract sizing, and a frequency-appropriate annualization factor are still required.
