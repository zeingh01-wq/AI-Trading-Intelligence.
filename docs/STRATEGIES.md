# Independent strategy signal hypotheses

The research layer currently exposes three independent signal generators:

- SMA crossover: trend-following hypothesis.
- RSI threshold recovery: mean-reversion hypothesis; an entry occurs only after RSI recovers above the oversold threshold, and an exit instruction occurs after it falls back below the overbought threshold.
- Prior-window breakout: momentum hypothesis; the current completed close is compared with the high/low of strictly prior candles.

All functions return one signal per candle. A signal belongs to the candle whose close made it knowable. A realistic simulator must execute no earlier than the next candle's open and apply the same fees, slippage, position sizing, and risk controls to every strategy.

These generators are deliberately not yet combined into an ensemble. The current production backtester remains the SMA-specific baseline; do not interpret signal-only tests as a performance comparison. Next engineering gate: a generic signal-driven execution engine, then identical-cost walk-forward evaluation on real, correctly timestamped market data.
