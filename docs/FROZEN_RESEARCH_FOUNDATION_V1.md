# Frozen Research Foundation — XAUUSD v1

**Status: protocol draft committed for review; not a broker-calibrated execution model.**
**Purpose:** establish one reproducible data and evaluation foundation before comparing strategy schools. This document does not claim an edge and does not authorize paper or live trading.

## 1. Non-negotiable research rules

1. One canonical dataset version, identified by SHA-256. Every report records the hash, provider, retrieval method, date range, timezone, price side, timeframe, and parser version.
2. Never merge or average providers. A feed that fails the consistency gate remains a separate experiment.
3. No future information: indicators use only completed candles; higher-timeframe context is available only after that higher-timeframe candle has closed.
4. Signal timing is fixed: a signal formed at a completed M5 close may execute no earlier than the next M5 candle open.
5. All strategy families are independent experiments. Do not blend schools or vote across them until independent evidence shows an improvement under the same evaluation protocol.
6. Freeze candidate definitions, parameters, costs, sizing, exits, data-cleaning rules, and report metrics before opening the final holdout.
7. No parameter tuning, candidate ranking, feature selection, or strategy selection on the final holdout.
8. A failed candidate stays failed for that holdout. A revised candidate requires a new later holdout; the old holdout cannot be reused as untouched confirmation.
9. A successful software run is not evidence of profitability. Missing evidence is a fail / not-evaluable state, never a pass.
10. No automated broker login, live order placement, or capital deployment is part of this research foundation.

## 2. Instrument and market data

- Instrument: XAUUSD (spot gold CFD/OTC feed, not centralized exchange-traded gold futures).
- Canonical research source currently available: Dukascopy historical XAUUSD **bid** candles, M5, requested UTC range 2010-01-01 through 2026-01-01.
- This is a public-feed research dataset, not Exness account execution history and not a complete bid/ask/tick dataset.
- Keep GetData, Dukascopy, and any later broker export in separate source partitions. Compare exact common UTC candle-open timestamps first. If median absolute close-price difference exceeds the configured 0.1% gate, mark MISMATCH_DO_NOT_MERGE.
- Do not infer data rights from the downloader package license. Confirm provider terms before redistribution or commercial use.

### Required raw candle schema

Each row must represent one M5 candle and contain:
- timestamp: UTC candle-open timestamp, unambiguous ISO-8601 or epoch converted to UTC;
- open, high, low, close: finite positive prices in the same quote convention;
- volume: provider tick-volume field if present, explicitly labelled tick volume (not centralized traded volume).

Validation:
- timestamps strictly increasing after sorting; duplicate timestamps are rejected and reported, not silently averaged;
- OHLC values finite and positive;
- high >= max(open, close, low), low <= min(open, close, high);
- no forward-fill of OHLC across missing intervals;
- preserve the original raw file unchanged and record SHA-256 before parsing;
- record row count, first/last timestamp, duplicate count, invalid-row count, observed gaps, and exact missing-interval diagnostics;
- do not call every elapsed-time gap a missing tradable candle until a date-bounded provider-specific session/holiday calendar is verified;
- any repair or exclusion must be deterministic, documented, counted, and reproducible.

### Timeframes and construction

- M5 is the canonical execution timeframe.
- M15, H1, and H4 are derived from M5 only for this source version; do not mix prebuilt candles from another provider.
- Resample using UTC-aligned intervals and OHLC aggregation: first open, maximum high, minimum low, last close; sum volume only if its meaning is consistent and documented.
- A higher-timeframe candle is usable only after its interval is complete. No partial H1/H4 candle may leak into an earlier M5 decision.
- Gaps must remain visible; resampling must not manufacture candles across closures.
- M1 is excluded from v1.

### Intended roles

- H4: broad regime / directional context.
- H1: trend and structure context.
- M15: setup and market-structure conditions.
- M5: signal confirmation and execution timing.
- These are research roles, not a claim that any timeframe combination is profitable.

## 3. Dataset partitioning and chronology

For the current long-history workflow:
- First 80% of sorted valid M5 observations: development region.
- Latest 20%: FINAL HOLDOUT, RESERVED_NOT_EVALUATED.
- The boundary timestamps and counts may be recorded for provenance. The holdout must not be resampled for strategy use, have indicators/signals generated, be backtested, ranked, tuned, or have performance metrics computed before the one-time evaluation.
- All exploratory screening and walk-forward diagnostics operate strictly inside the first 80%.
- Within development, use chronological walk-forward folds only. Training precedes testing; no random shuffle. Test windows do not overlap. Each fold's warmup data must precede its test window.
- Report every fold, including negative and under-sampled folds. Never report only an average.
- If a fold has too few trades, label it insufficient evidence rather than silently dropping it.

## 4. Execution model shared by all candidates

- Decision output: BUY, SELL, EXIT, or WAIT. WAIT is a valid outcome.
- Entries occur at the next M5 open after the completed signal candle.
- Long and short trades are evaluated symmetrically where the strategy definition supports both.
- Stop/target collisions within one OHLC candle are resolved conservatively; do not assume the favorable order.
- Gaps through stops are filled at the first realistically available price under the simulator's documented gap rule, not at an impossible stop price.
- No same-candle re-entry after an exit.
- Open positions at the end of a test segment are liquidated using the documented conservative end-of-data rule; report these separately.
- Position sizing uses a predeclared risk budget and explicit instrument contract assumptions. Reject a trade if broker minimum size would breach the risk budget.
- All candidates use the same capital, cost scenarios, risk cap, fill conventions, and evaluation dates. Strategy-specific stops/exits are allowed only when declared as part of that candidate before evaluation.
- The existing screening harness currently uses 1% risk, 0.5% stop distance, and 1.0% target distance as common screening assumptions. Treat these as fixed screening mechanics, not optimized values and not proof of broker-accurate lot sizing. Any different school-specific exit logic must be registered before the formal run.

## 5. Execution costs and Exness boundary

Selected account target: Exness Standard. Public account terms document zero Standard commission, but this does not mean zero trading costs.

Known published profile facts recorded in the repository:
- contract size: 100 troy ounces per lot;
- published pip size: 0.01;
- minimum volume: 0.01 lot;
- Standard commission: none;
- market execution and variable spread;
- swaps may apply.

Still required from the user's own MT4/MT5 symbol specification and account history:
- account currency;
- exact symbol and contract specification;
- tick size and tick value per lot in account currency;
- lot step and account-specific volume limits;
- time-aligned historical bid/ask or spread observations;
- long/short swap values and rollover calendar;
- margin requirements and account-currency conversion where relevant.

Until these are supplied and validated, the model is **public-feed research with cost sensitivity**, not an Exness-calibrated backtest.

Current research sensitivity scenarios (not claimed as historical broker quotes):
- Base: commission 0; spread 2.0 bps; slippage 1.0 bps.
- Adverse 1.5x: commission 0; spread 3.0 bps; slippage 1.5 bps.
- Adverse 2.0x: commission 0; spread 4.0 bps; slippage 2.0 bps.

Keep spread and slippage as separate fields. Do not substitute advertised minimum spread for historical XAUUSD spread. If historical bid/ask is unavailable, clearly label all cost results as scenario estimates. Swap, financing, margin, market impact, partial fills, and dynamic liquidity are not fully represented by the current simplified simulator; do not claim full execution realism.

## 6. Strategy-school registration

Before a candidate is run, create a registration record containing:
- unique candidate ID and school/family;
- plain-language hypothesis and market condition it expects to exploit;
- exact entry, exit, stop, invalidation, and re-entry rules;
- all indicator definitions, lookbacks, thresholds, and parameter values;
- timeframe inputs and exact candle-availability timing;
- long/short eligibility;
- risk sizing and maximum concurrent exposure;
- required data fields and any proxy limitations (for example, tick volume is not exchange volume);
- code commit SHA and configuration hash;
- reason for inclusion, fixed before results are viewed.

Each school is tested alone. A school may contain multiple predeclared variants, but the full candidate count must be reported to expose multiple-testing risk. No undocumented parameter search. Machine learning is optional and must use chronological/nested validation, training-only feature selection, and no random leakage.

## 7. Required baselines and metrics

Every candidate must be compared on the same dates with:
- no-trade / cash baseline;
- a simple transparent benchmark appropriate to the instrument and exposure;
- the candidate under base, 1.5x, and 2.0x cost scenarios.

Report, at minimum:
- total net return and annualized return where meaningful;
- net PnL and equity curve;
- maximum drawdown in currency and percent, plus drawdown duration;
- closed trade count, exposure, time in market, and average holding time;
- win rate, average win, average loss, payoff ratio;
- expectancy per trade after all modeled costs;
- profit factor;
- Sharpe and downside-risk measure with stated sampling assumptions;
- fold-by-fold and market-regime results;
- long/short breakdown;
- cost sensitivity and trade concentration;
- confidence interval for expectancy using the predeclared dependence-aware method;
- data quality warnings, limitations, and all rejected/missing evidence.

Do not compare raw returns without considering exposure, drawdown, and costs. Do not treat a high win rate as an edge by itself.

## 8. Predeclared research acceptance gate

A candidate is not eligible for paper trading unless all hard requirements are evidenced on the untouched holdout:
- at least 100 closed trades; otherwise INSUFFICIENT_EVIDENCE;
- combined net expectancy positive after modeled costs;
- lower bound of the predeclared 95% dependence-aware expectancy confidence interval > 0;
- combined profit factor > 1.10;
- at least 70% of adequately sampled chronological folds positive in both return and expectancy;
- worst-fold drawdown within a numeric risk ceiling declared before the holdout;
- positive result under the predeclared 1.5x adverse-cost scenario;
- no single trade, short date range, direction, session, or regime dominates the result;
- no unresolved data-quality or broker-calibration blocker that invalidates the claim being made.

Aggregate holdout metrics must be calculated from the combined chronological trade/equity sequence, not by averaging fold returns. Bootstrap method, block length, resample count, seed, and sensitivity analysis must be fixed before opening the holdout. A gate PASS is research acceptance only, not a promise of future profit and not automatic authorization for live orders.

## 9. What is frozen and what is still blocked

Frozen for v1 research:
- XAUUSD;
- Dukascopy bid M5 source kept separate;
- UTC candle-open convention;
- derived M15/H1/H4 from M5;
- chronological 80/20 development/holdout reservation;
- next-M5-open execution;
- conservative OHLC stop/target handling;
- base / 1.5x / 2.0x cost-sensitivity scenarios;
- common reporting and fail-closed acceptance gate;
- independent school testing and no holdout tuning.

Blocked before any claim of broker-calibrated performance:
- verified Exness account currency, tick size/value, lot step and exact symbol specification;
- historical Exness bid/ask or spread data;
- swap/financing and margin model;
- complete date-bounded Dukascopy session and holiday calendar for all years;
- independent source confirmation / feed parity;
- final candidate freeze and one-time untouched-holdout evaluation.

## 10. Change-control policy

After v1 is frozen:
- no changes to candidate rules, parameters, costs, data filters, or thresholds because a result looks disappointing;
- engineering fixes are allowed only for demonstrable defects (bug, leakage, invalid data handling, broken accounting). Every fix must add a regression test, be documented, and invalidate/restart any affected run;
- methodological changes require a new version number, written rationale, and a fresh evaluation period where necessary;
- never overwrite prior reports. Keep versioned artifacts and commit hashes;
- report negative results honestly. The least-bad candidate is not a winner.

## 11. Decision states

- DATA_BLOCKED: required provenance or data integrity is not established.
- RESEARCH_ONLY: development diagnostics available; no candidate confirmed.
- INSUFFICIENT_EVIDENCE: sample or trade count too small.
- FAIL: one or more predeclared acceptance gates failed.
- PASS_RESEARCH: all predeclared research gates passed; paper validation may be proposed separately.
- PAPER_VALIDATION: frozen candidate being monitored without live capital.
- LIVE_NOT_AUTHORIZED: default state unless a separate explicit review and user authorization occur.

**Current project state:** RESEARCH_ONLY. No demonstrated positive edge. No candidate approved for paper or live trading.
