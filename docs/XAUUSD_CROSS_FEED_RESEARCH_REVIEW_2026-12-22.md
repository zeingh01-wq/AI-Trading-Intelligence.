# XAUUSD cross-feed research review — 2026-12-22

## Run provenance
- Workflow: XAUUSD Dukascopy cross-feed validation
- Run ID: 50964873056
- Commit: 3e01379ed25e205b6d9b274a874afc08aa1b9190
- Workflow conclusion: success; download, comparison, frozen research suite, and artifact upload steps all completed.
- Artifact: xauusd-dukascopy-crosscheck (ID 17508695216; SHA-256 c809548fe403351b2aaed95659cef0badc46fdfb4c52e61cccface39559baacf)
- Research sample in this artifact: 35,976 Dukascopy M5 bars from 2026-03-26 00:00 UTC to 2026-09-25 20:55 UTC. This is a recent six-month window, not the 2010–2025 long-history dataset.

## Cross-feed gate
The two retrieval feeds were compared on 35,874 common UTC candle-open timestamps:
- Median absolute close difference: 0.3405309% of the getdata close.
- Predeclared threshold: 0.1%.
- Result: MISMATCH_DO_NOT_MERGE.
- Correlation was 0.9961, but close exact-match rate was only 0.0279%; high correlation does not make the price series interchangeable.
- Each feed must remain separate. No merging, pooling, or treating the second retrieval channel as independent venue validation is permitted.

## Frozen MTF baseline on the Dukascopy six-month window
- Five chronological, non-overlapping test folds.
- Mean fold return: -0.1612%; median: -0.6201%.
- Positive folds: 2/5.
- Closed trades: 11 total.
- Mean fold maximum drawdown: 1.1333%.
- This sample is too short and the trade count too small to establish an edge. It does not supersede the separate 2010–2025 development results.

## Rule-based proxy screen
All 12 coded M5 proxies had negative total return and profit factor below 1 in this artifact. PF range: 0.2568–0.7421. Examples:
- Volume VWAP reclaim: -95.76%, PF 0.2883, 2,321 trades.
- SMC liquidity sweep: -83.85%, PF 0.4037, 1,192 trades.
- Volume relative breakout: -23.35%, PF 0.7378, 284 trades.
These are coded proxies, not complete implementations of all 15 schools. Results reject these implementations under this test setup, not the underlying trading schools.

## ML walk-forward
Three fold-local logistic models each had 0/5 positive test folds:
- Momentum: mean -10.32%, median -8.67%, 341 closed trades.
- Mean reversion: mean -9.88%, median -7.47%, 365 closed trades.
- Volatility regime filter: mean -9.52%, median -8.77%, 321 closed trades.
No model passed.

## Data quality limitations
- Observed time gaps are descriptive only; without a verified XAUUSD session calendar, they cannot be labeled missing-data defects.
- Dukascopy data is bid-side; spread and ask execution are approximated by fixed costs.
- This simulator does not model the user's actual Exness margin, leverage, swaps, variable spreads, or execution latency.
- OHLC and tick volume do not provide order-book depth or true exchange volume-at-price.

## Decision
- Research only. No candidate approved for paper or live trading.
- Keep the 2010–2025 long-history holdout reserved and untouched.
- Do not tune rules against these results or merge mismatched feeds.
- Next work: inspect and test broker-independent sizing/accounting diagnostics; obtain the complete 15-school list/specifications before claiming coverage; source a verified session calendar; keep each data feed isolated.
