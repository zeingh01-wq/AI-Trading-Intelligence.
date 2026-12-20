# Backtest methodology and limitations

- Signals are calculated from completed candle closes. Entries occur at the next candle open, not at the signal close.
- Long-only SMA crossover: enter when the fast SMA crosses above the slow SMA; exit on a bearish condition, stop loss, or take profit.
- Fees and adverse slippage are applied on entry and exit.
- Position size is limited by both the configured fraction of equity at risk to the stop and available cash.
- If stop and target are both touched in one candle, the stop is assumed to occur first. This is a conservative simplification; OHLC candles cannot reveal the true intrabar path.
- An open position at the end is marked to the final close, not force-closed. The final mark-to-market value is not a realized trade.
- No funding, borrow costs, taxes, liquidity constraints, partial fills, market impact, corporate actions, or survivorship-bias corrections are modeled.
- Results are sensitive to data quality, candle interval, parameter choices, and market regime. Backtests can overfit and do not predict future returns.

This is a research/education tool, not investment advice or a live trading system.
