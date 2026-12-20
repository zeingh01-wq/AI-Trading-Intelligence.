# Generic signal execution and strategy comparison

The project now has a generic long-only execution engine that accepts one completed-bar signal per candle. Signal at index *i* is executed no earlier than candle *i+1* open. All registered strategies use the same starting capital, fee, slippage, risk fraction, stop-loss, and take-profit settings. If OHLC data indicates both stop and target were touched in one candle, the stop is assumed first.

The registry currently contains three independent hypotheses: SMA trend-following, RSI mean-reversion, and prior-window breakout momentum. The comparison runner returns per-strategy trades, equity curves, and performance diagnostics. It does not optimize parameters or combine strategies.

Important validation protocol:
1. Define strategy parameters using training data only.
2. Freeze parameters before validation and test.
3. Evaluate every strategy on the same chronological windows and identical costs.
4. Aggregate walk-forward test windows; report variability and trade counts, not just the best return.
5. Keep a final untouched holdout until all design choices are frozen.

The comparison runner accepts the candle window supplied by the caller; it does not itself enforce a train/test split. Synthetic sample candles are useful for software tests only. No live XAUUSD data or evidence of profitability is included.
