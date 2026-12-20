# AI Trading Intelligence — Core Blueprint

## Mission
Build a free, research-first quantitative trading intelligence system. It must evaluate evidence, compare hypotheses, quantify uncertainty, and prefer WAIT when evidence is insufficient. It is not an indicator-alert bot and must never promise profits.

## Non-negotiable constraints
- Zero-cost development and operation wherever practical; no paid API keys or subscriptions as a requirement.
- Offline-first core: historical data, indicators, strategy research, backtesting, and reports must work locally without an internet connection.
- No broker, exchange, wallet, or live-order integration in the initial phases.
- Demo/paper trading only after the research and validation layers are credible. Live trading is prohibited unless the user separately approves it after evidence-based review.
- No strategy is promoted because of one attractive backtest or a high win rate alone.

## Initial market and timeframe design
- Primary instrument: XAUUSD (gold).
- H4/H1: higher-timeframe regime and directional context.
- M15: market structure and setup context.
- M5: execution timing and risk placement.
- M1 is excluded initially to reduce noise, cost sensitivity, and false precision.
- The system must support BUY, SELL, and WAIT; WAIT is a valid and often preferred outcome.

## Research families
Treat each family as an independent hypothesis first. Evaluate it alone before testing combinations:
1. Wyckoff market phases, accumulation/distribution, springs and upthrusts.
2. SMC/ICT concepts such as liquidity, displacement, order blocks, and fair-value gaps, each translated into explicit testable rules.
3. Volume analysis and Volume/Market Profile concepts, with clear data-source limitations for spot FX/CFD volume.
4. Quantitative methods: trend, momentum, volatility, mean reversion, regime filters, and statistical baselines.
5. Machine learning only after a reliable labeled dataset and leakage-safe validation exist; begin with simple interpretable models before complex models.

The project currently implements a working matrix of 15 independent candidate hypotheses across these five families (12 rule-based and 3 fold-local ML). This is a testable research matrix, not a recovered canonical list of 15 previously named schools. Do not misrepresent proxy rules as full discretionary concepts; formalize each rule, document assumptions, and test it independently.

## Evidence and validation rules
- Use multi-year historical data across different market regimes when reliable data is available.
- Separate development, validation, and untouched out-of-sample periods chronologically.
- Use walk-forward evaluation; never randomly shuffle time-series observations.
- Prevent look-ahead bias, survivorship bias where relevant, and data leakage.
- Include spread, commissions, slippage, and realistic execution assumptions; document gaps and limits in XAUUSD volume data.
- Report net return, maximum drawdown, risk-adjusted return, expectancy, profit factor, trade count, exposure, and stability across periods. Win rate is never a standalone success metric.
- Compare every candidate against simple baselines and a no-trade baseline.
- Reject or quarantine fragile strategies that depend on narrow parameter settings or one market period.
- Combine research families only when out-of-sample evidence shows a repeatable improvement over the individual components.

## Architecture roadmap
1. Data foundation: validated OHLCV schema, source/provenance metadata, timeframe alignment, missing-data checks, and offline import.
2. Indicator and feature layer: transparent calculations with unit tests and no future-data access.
3. Market-regime and structure layer: explicit, auditable rules for higher-timeframe context and lower-timeframe setups. A first causal H4/H1 trend + M15 breakout + M5 trigger baseline now exists; it is a prototype, not a validated edge. A separate rolling OHLC regime labeler now emits trend/range/volatility/transition labels, and completed trades are attributed to their entry regime in diagnostic reports. Walk-forward test folds now include fold-local regime attribution using causal history through each fold's test end; these diagnostics do not filter trades or alter the baseline. This is not a trade filter; each regime needs adequate independent out-of-sample evidence before any filter experiment.
4. Strategy laboratory: 12 independent rule-based hypotheses and 3 fold-local logistic ML candidates, consistent signal interface, and common cost assumptions.
5. Backtesting engine: next-bar execution, stop/target handling, equity accounting, and detailed trade logs. A separate broker-spec-aware XAUUSD path now connects explicit ContractSpec lot sizing to tick-value PnL, spread, slippage, and per-side commission. It requires user-supplied official broker specifications; the legacy percentage-quantity simulator remains separate and clearly labeled.
6. Validation laboratory: chronological splits, MTF and ML walk-forward tests, frozen-signal execution-cost sensitivity, a second-feed comparison workflow, and baseline comparisons. Initial tests on a short public sample have not found a robust positive edge. The first GetData-vs-Dukascopy comparison also found time-varying price-level discrepancies, so those feeds are quarantined from pooling until their differences are explained.
7. Decision engine: a first auditable BUY/SELL/WAIT baseline now emits stable reason codes and four-component agreement counts. These counts are explicitly not probabilities; calibration, regime-aware risk limits, and evidence of edge remain future gates.
8. Paper-trading monitor: only after prior gates pass; no real orders.
9. Learning/research loop: record outcomes and propose experiments, but never silently rewrite or deploy a strategy.

## Release gates
- Gate A: data and backtest correctness tests pass.
- Gate B: no look-ahead/leakage checks and execution-cost tests pass.
- Gate C: out-of-sample and walk-forward results are stable enough to justify a paper-trading trial.
- Gate D: paper-trading behavior is reviewed over a meaningful sample and explicitly approved by the user.

No gate implies guaranteed future performance. The current SMA/RSI prototype is only a software smoke-test foundation, not the final trading brain.


## Broker-spec execution gate

The broker-aware backtest must not be run with guessed specifications. The selected broker/account is now Exness Standard. Official public facts recorded in `docs/EXNESS_STANDARD_XAUUSD.md` include XAUUSD contract size, pip size, min/max volume, and zero Standard commission. The user's platform/account must still establish account currency, actual tick size and tick value in that currency, lot step, historical bid/ask spread, swaps, and applicable margin schedule. The current model still omits margin, leverage, swaps, variable spreads, and partial fills; passing software tests does not validate broker fidelity or establish a trading edge.


## Statistical uncertainty and final holdout

The long-history runner reserves the latest chronological 20% of the dataset as RESERVED_NOT_EVALUATED; all development walk-forward and descriptive metrics use only the first 80%. The final segment is to be opened once only after candidate, parameters, costs, and analysis are frozen. A circular moving-block bootstrap estimates the confidence interval from ordered net holdout trade PnL; predeclared block-length sensitivity is mandatory. See docs/FINAL_HOLDOUT_PROTOCOL.md and docs/CONFIDENCE_INTERVALS.md. The 15 rule/ML candidates are simplified proxies, statically catalogued in docs/HYPOTHESIS_AUDIT.md, and remain unapproved.
