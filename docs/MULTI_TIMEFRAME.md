# Multi-timeframe XAUUSD decision layer

`analyze_multi_timeframe(h4, h1, m15, m5)` emits BUY, SELL, or WAIT research decisions for each completed M5 candle.

## Explicit rule set (prototype)
- H4: slow/fast SMA directional regime.
- H1: same directional regime filter.
- M15: close outside the prior lookback range (breakout setup).
- M5: fresh fast/slow SMA crossover (timing trigger).
- BUY or SELL is emitted only when all four layers agree; otherwise WAIT.

The defaults are deliberately simple research parameters, not optimized settings and not a claim that this is a profitable strategy. The five named research families in the project blueprint (Wyckoff, SMC/ICT, Volume/Market Profile, quantitative methods, and machine learning) remain separate hypotheses; this first MTF implementation is a transparent quantitative baseline, not an implementation of all 15 knowledge-library schools.

## Causality and timestamps
All timestamps must denote candle opens, be strictly increasing, and align to the relevant UTC timeframe. A higher-timeframe candle is included only if its close time is no later than the M5 decision time. A decision is stamped at the M5 close. It is not an order: a future backtest must execute no earlier than the next M5 open.

## Limits
- No broker data, spreads, swap, contract size, tick value, or execution model is inferred.
- No volume profile or institutional order-flow claims are made from ordinary spot/CFD OHLCV.
- This module does not size positions, set stops, optimize parameters, or place orders.
- Test on real, licensed XAUUSD history with broker session metadata and realistic costs before drawing conclusions.
