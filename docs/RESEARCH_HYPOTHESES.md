# Fifteen-hypothesis research matrix

The project previously identified five broad research families: **Wyckoff**, **SMC/ICT**, **Volume/Market Profile**, **quantitative analysis**, and **machine learning**. To make those families testable, this build defines three independent candidate hypotheses per family. This is an explicit working research matrix, not a claim that every candidate was previously selected or validated.

| ID | Family | Candidate hypothesis | Observable input / limitation |
|---:|---|---|---|
| 1 | Wyckoff | Spring / upthrust with relative tick-volume confirmation | OHLC + tick volume; proxy, not order flow |
| 2 | Wyckoff | Sign of strength / sign of weakness breakout | Range close + relative tick volume |
| 3 | Wyckoff | Low-volume support / resistance retest | OHLC + tick volume; simplified retest proxy |
| 4 | SMC/ICT | Liquidity sweep and reclaim | Prior swing high/low sweep + close back inside |
| 5 | SMC/ICT | Displacement candle with three-bar fair-value gap | OHLC-only gap proxy |
| 6 | SMC/ICT | Break of structure / change of character | Prior rolling swing break; simplified structure proxy |
| 7 | Volume / Market Profile | Tick-volume VWAP reclaim | Tick-volume-weighted price, not exchange VWAP |
| 8 | Volume / Market Profile | Relative tick-volume breakout | Tick-volume spike + range breakout |
| 9 | Volume / Market Profile | Tick-volume-weighted close-bin POC reversion | Approximate POC proxy; not a true price-at-volume profile |
| 10 | Quantitative | SMA trend crossover | BUY on bullish cross; bearish cross is EXIT, not short entry |
| 11 | Quantitative | RSI threshold recovery | BUY on oversold recovery; overbought recovery is EXIT, not short entry |
| 12 | Quantitative | Prior-window breakout | Existing independent momentum baseline |
| 13 | Machine learning | Logistic next-horizon momentum classifier | Requires fold-local supervised training |
| 14 | Machine learning | Logistic mean-reversion classifier | Requires fold-local supervised training |
| 15 | Machine learning | Logistic volatility-regime filter | Predicts risk regime; must be evaluated as a filter, not a directional oracle |

## Implementation status

- Hypotheses 1–12 are implemented as separate causal signal generators in `trading_intelligence/hypotheses.py` and can be compared independently.
- Hypotheses 13–15 are implemented as pure-Python logistic classifiers in `trading_intelligence/ml_hypotheses.py`: momentum direction, mean-reversion direction, and volatility-regime filtering. They are trained independently inside each chronological fold; feature scaling and labels are fit using training rows only.
- The full-sample rule-based comparison output is exploratory and must not be used to select winners. ML results are fold-local but still require an untouched final holdout, adequate trade counts, and robustness across independent data sources.

## Evaluation rules

The twelve rule-based candidates are initially screened as standalone M5 triggers on the same historical series. They are not yet combined with the H4/H1/M15 context layer. The three ML candidates are trained and evaluated in chronological M5 folds. The separate MTF baseline tests the H4/H1/M15/M5 stack. These are distinct experiments and their results must not be mixed as if they shared one strategy definition.

- Each candidate is generated and scored independently first.
- No ensemble or voting system is allowed until independent out-of-sample results are stable.
- Parameters are frozen before each test fold; training, feature scaling, and thresholds must use training data only.
- All decisions are made from completed candles and execute no earlier than the next M5 open.
- Compare identical spread, fee, slippage, risk, and stop/target assumptions.
- Report trade count and uncertainty; do not rank strategies with tiny samples.
- Reserve a final untouched chronological holdout after research choices are complete.

## Data limitations

The public XAUUSD sample contains OHLC and tick volume. It does not contain exchange-traded volume, true bid/ask depth, order-book events, or institutional order flow. Therefore SMC/ICT, Wyckoff, and Market Profile features in this matrix are transparent price/volume proxies, not proof of institutional activity. The ML candidates are listed here but must not be represented as implemented until their training and fold-local validation code is present.
