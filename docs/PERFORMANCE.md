# Performance diagnostics

`evaluate_performance` adds expectancy, average win/loss, payoff ratio, annualized Sharpe, and two simple reference outcomes to a completed backtest.

## Interpretation rules

- Expectancy is average realized PnL per **closed trade**, in account-currency units.
- Sharpe is computed from consecutive equity-curve bar returns using sample standard deviation. Set `periods_per_year` to match the actual candle frequency; the default 252 is only a daily-bar convention.
- Buy-and-hold is a close-to-close price benchmark and currently excludes transaction costs, financing, and execution effects. It is contextual, not a perfectly matched portfolio simulation.
- No-trade is a zero-return capital-preservation reference.
- Open positions are marked to market in equity, but excluded from closed-trade statistics.
- Undefined ratios are reported as null rather than infinity.
- Do not rank or combine strategies from in-sample metrics. Use untouched chronological test data and walk-forward results, then compare stability across market regimes.
