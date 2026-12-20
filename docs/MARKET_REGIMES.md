# Causal market-regime labels (research feature)

The regime classifier is a descriptive, causal feature. It does not place trades,
alter the current BUY/SELL/WAIT engine, estimate probabilities, or claim an edge.

## Labels and calculations

- **unknown**: the rolling windows are not yet complete.
- **high_volatility**: current rolling mean true range is at least 1.50 times
  the median rolling mean true range over the configured volatility window.
- **trend_up / trend_down**: directional efficiency is at least 0.35 and the
  absolute net close move over the lookback is at least one current rolling ATR.
- **range**: directional efficiency is at most 0.20 and the absolute net move is
  at most half the current rolling ATR.
- **transition**: mixed evidence not meeting another definition.

Directional efficiency is absolute net close movement divided by the sum of
absolute one-bar close changes. The direction is assigned only for trend labels.
The defaults (20 bars, 50 ATR observations, 0.35, 0.20, 1.50) are transparent
starting hypotheses, not fitted or validated trading parameters.

## Causality and limitations

Each output at index *i* uses candles 0 through *i* only. Inputs must represent
completed, chronologically ordered candles; the caller is responsible for
passing only completed H4/H1 bars when classifying higher-timeframe context.
The implementation does not infer missing bars, session boundaries, spread,
liquidity, news, or broker-specific volatility. It is sensitive to the selected
bar interval and data feed. It is not an ADX implementation.

Unit tests cover warm-up, directional labels, invalid thresholds, and the
invariance of earlier labels when a future candle is changed. These tests
establish software behavior, not market predictive value.

## Research gate

Do not use these labels as a filter until a separate walk-forward study reports
per-regime sample counts, net expectancy, profit factor, drawdown, returns,
risk-adjusted metrics, costs, and stability across distinct time periods and
feeds. Small per-regime samples must be marked inconclusive. Compare any
filter against the unchanged baseline and no-trade benchmark; preserve an
untouched final holdout. Never optimize thresholds on the final test period.
