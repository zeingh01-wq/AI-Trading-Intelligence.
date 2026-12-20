# AI Trading Intelligence

A free, local-first research and backtesting toolkit for learning and testing trading ideas using historical CSV data. Educational software only: it does not predict guaranteed profits and is not financial advice.

## Features
- Read OHLCV candles from CSV files.
- Calculate simple moving averages and RSI.
- Compare 15 independent Wyckoff, SMC/ICT, tick-volume/Market Profile proxy, quantitative, and fold-local ML hypotheses separately.
- Backtest a moving-average crossover strategy.
- Apply fees and slippage.
- Simulate stop-loss and take-profit exits using only information available at each candle.
- Export trade history and an equity curve; report return, win rate, profit factor, and maximum drawdown.
- Run with Python's standard library; no paid services or third-party packages required.

## Safety boundary
This version is offline and does not connect to brokers, exchanges, wallets, or live trading APIs. Never treat a backtest as a forecast. Synthetic sample data is explicitly labeled and must not be mistaken for real market prices.

## Requirements
Python 3.10 or newer.

## Run
```bash
python -m unittest discover -s tests -v
python main.py --help
python main.py backtest --csv data/sample_ohlcv.csv --output results
python main.py walk-forward --csv data/sample_ohlcv.csv --train-size 500 --test-size 200 --strategies sma_crossover,rsi_reversion,breakout --output results/walk_forward.json
python main.py inspect-xauusd --csv XAUUSD_M15.csv --timeframe 15m
python main.py analyze-xauusd --h4 XAUUSD_H4.csv --h1 XAUUSD_H1.csv --m15 XAUUSD_M15.csv --m5 XAUUSD_M5.csv --output results_mtf
```

Read `PROJECT_BLUEPRINT.md` for the non-negotiable system design and research gates. See `docs/DATA_FORMAT.md`, `docs/XAUUSD_IMPORT.md`, `docs/WALK_FORWARD.md`, and `docs/TIMEFRAMES.md` before using your own data. The XAUUSD inspection command validates a manually supplied CSV; the multi-timeframe command produces causal H4/H1/M15/M5 research decisions. Neither command downloads market data or places trades. See `reports/DUKASCOPY_CROSSCHECK_2026-12-20.md` for the cross-feed audit and Dukascopy rerun, and `docs/DUKASCOPY_CROSSCHECK.md` for the second-feed validation workflow. See `reports/HYPOTHESIS_SCREENING_2026-12-20.md` for the first fifteen-hypothesis results and `reports/INITIAL_XAUUSD_RESEARCH_2026-12-20.md` for the MTF baseline report. See `docs/RESEARCH_HYPOTHESES.md`, `docs/MULTI_TIMEFRAME.md`, `docs/MULTI_TIMEFRAME_BACKTEST.md`, and `docs/PUBLIC_DATA_RESEARCH.md` for the rules, assumptions, data attribution, and reproducible public-sample research workflow. GitHub Actions can run a public XAUUSD sample analysis and publish a results artifact. The MTF command runs a simplified cost-aware long/short historical simulation; it is not calibrated to a broker contract.

Decision explainability: the H4/H1/M15/M5 baseline now emits stable reason codes and transparent four-component agreement counts (not probabilities or calibrated confidence). See `docs/DECISION_EVIDENCE.md`. A separate causal market-regime labeler (trend_up, trend_down, range, high_volatility, transition, unknown) and per-regime trade attribution are available for research only; they do not alter trading decisions and are not a validated filter. Small regime samples are flagged inconclusive. Walk-forward folds now carry their own causal per-regime trade diagnostics, without filtering or changing trades. See `docs/MARKET_REGIMES.md`, `docs/REGIME_PERFORMANCE.md`, and `docs/WALK_FORWARD.md`.\n\nSelected broker profile: Exness Standard for XAUUSD. See `docs/EXNESS_STANDARD_XAUUSD.md` for official published specifications, fields that still require MT4/MT5 verification, and the rule against inventing historical spread or account-currency tick values. The account type is selected, but broker-calibrated testing remains gated on those missing platform-specific values.\n\nBroker-explicit risk sizing research utility: see `docs/POSITION_SIZING.md` and `trading_intelligence/position_sizing.py`. It requires manually verified broker contract/tick specifications and is not yet integrated into the backtest engine.


## Broker-spec-aware XAUUSD research

A separate command now supports contract-aware lot sizing and tick-value PnL. It refuses to run without an explicit broker specification JSON and an explicit commission assumption:

```bash
python main.py analyze-xauusd-broker \
  --h4 XAUUSD_H4.csv --h1 XAUUSD_H1.csv \
  --m15 XAUUSD_M15.csv --m5 XAUUSD_M5.csv \
  --contract-spec-json broker_xauusd_spec.json \
  --commission-per-lot-per-side 0.0 \
  --output results_broker
```

The JSON must contain exactly these fields, populated from the selected broker's official XAUUSD instrument sheet: `contract_size`, `tick_size`, `tick_value_per_lot`, `lot_step`, `min_lot`, and `max_lot`. Tick value must already be denominated in the account currency. No example broker values or defaults are supplied. See `docs/BROKER_SPEC_BACKTEST.md` for accounting assumptions and limitations. This path still does not model margin, leverage, swaps, or variable spreads and cannot place orders.


### Market data quality gate

The Dukascopy cross-feed research applies an explicit 0.1% median absolute close-difference gate. A `MISMATCH_DO_NOT_MERGE` result blocks pooling the feeds; independent single-feed research remains separately labeled. See [Market feed consistency gate](docs/DATA_QUALITY_GATE.md).


### Latest research outcome (2026-12-20)

See [the latest XAUUSD research results](reports/XAUUSD_RESEARCH_RESULTS_2026-12-20.md). The current public-sample and Dukascopy tests are negative overall, and the two feeds failed the 0.1% consistency gate. No strategy is approved for live trading.


Data-quality diagnostics now include per-feed observed UTC time-gap summaries. They are descriptive only and do not mistake normal gold-market closures for missing tradable candles; a verified session calendar is required before classifying gaps. See [the data-quality gate](docs/DATA_QUALITY_GATE.md).

A date-bounded Dukascopy XAU/USD 2026 summer schedule reference is stored at `config/session_calendars/dukascopy_xauusd_2026_us_dst_profile.json`. It is **not enabled** in the cross-feed pipeline because its special US-holiday intervals are not yet fully encoded. The calendar classifier requires explicit profile validity dates and rejects out-of-window candles; see [the session-calendar notes](docs/DATA_QUALITY_GATE.md).

### Profitability-first research gate

See [`docs/PROFITABILITY_RESEARCH_PLAN.md`](docs/PROFITABILITY_RESEARCH_PLAN.md) for the staged process, untouched-holdout rules, execution-cost stress tests, and explicit candidate acceptance checklist. No candidate currently passes; thresholds are governance rules, not evidence of profitability.


### Statistical confidence and untouched holdout

A circular moving-block bootstrap utility now estimates a dependence-aware percentile interval for chronological net trade expectancy; see [docs/CONFIDENCE_INTERVALS.md](docs/CONFIDENCE_INTERVALS.md). The long-history runner reserves its latest 20% as a final holdout and does not evaluate it during development. See [docs/FINAL_HOLDOUT_PROTOCOL.md](docs/FINAL_HOLDOUT_PROTOCOL.md). The 15 candidates are explicitly audited as simplified proxies in [docs/HYPOTHESIS_AUDIT.md](docs/HYPOTHESIS_AUDIT.md). None is approved or claimed profitable.
