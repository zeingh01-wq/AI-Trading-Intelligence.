# Per-regime trade attribution

Both `analyze-xauusd` and `analyze-xauusd-broker` now include
`per_regime_trade_attribution` in `summary.json`.

Each completed trade is assigned to the causal market-regime label on the
immediately preceding completed candle (the signal candle). The fill occurs
at the entry candle open, so using that candle's high, low, or close would leak
future information into the attribution. Entries with no preceding candle are
counted as unmatched. The report includes the number of candles and trades,
net PnL, return relative to a stated reference equity, expectancy, profit
factor, win rate, maximum drawdown of a diagnostic sub-ledger, and an
unannualized trade-level Sharpe-like statistic.

## Interpretation safeguards

- This is attribution, not a regime filter: it does not change BUY/SELL/WAIT
  decisions or skip trades.
- Each regime sub-ledger starts at the same reference equity. Its returns and
  drawdowns are not additive and do not represent a portfolio split.
- The trade Sharpe-like statistic is unannualized and uses sequential
  trade-level returns; it is not directly comparable to a time-series Sharpe.
- Regimes with fewer than 30 trades are marked `insufficient_sample`.
- A trade whose entry timestamp does not exactly match an input M5 candle is
  counted as unmatched rather than silently assigned.
- The classifier uses only the signal candle and earlier candles for each
  trade. This is a descriptive label, not a predictive probability.

Do not select the best-looking regime after seeing the same test period and
then report it as evidence. A future regime filter must be frozen in advance,
evaluated on separate chronological out-of-sample periods, and compared with
the unchanged baseline and no-trade benchmark, including costs and a final
untouched holdout.
