# Profitability-first research plan

**Status: research protocol only. No strategy currently passes the profitability gate.**

## Objective

Find a repeatable positive net expectancy for XAUUSD that survives realistic execution costs and untouched chronological evaluation. The objective is not to maximize one historical backtest return. Capital preservation and robustness take priority over trade frequency.

## Current evidence and decision

The 2026-12-20 public sample covers only 2026-03-26 to 2026-09-25. The current multi-timeframe baseline was negative on both tested feeds, rule-based candidates were negative in the initial screen, and ML candidates were negative in walk-forward folds. GetData and Dukascopy failed the configured cross-feed consistency gate and must remain separate. These findings mean **no positive edge has been demonstrated**; they do not prove that no future strategy can work.

## Research sequence

1. **Data before strategy.** Obtain a materially longer XAUUSD history with provenance, UTC timestamps, bid/ask or tick data where possible, and a verified broker/session calendar. Keep each provider as a separate dataset until its price construction and timestamps are understood. Never repair a mismatch by averaging feeds.
2. **Establish execution realism.** For Exness Standard, verify account currency, contract size, tick size/value, lot step, minimum volume, and actual variable spread from the user's own platform/export. Stress spread and slippage above observed typical levels. Model swaps and gaps before any overnight strategy is considered. Missing fields remain explicit blockers, not guessed defaults.
3. **Screen independent hypotheses.** Evaluate each rule family separately on training data. Include a no-trade baseline and a simple benchmark. Reject strategies whose apparent edge disappears after costs or depends on a few outlier trades.
4. **Develop only on training data.** Any parameter search, feature selection, regime thresholds, or strategy selection must be confined to a chronological training/validation process. Use nested chronological validation when comparing many candidates. Do not repeatedly inspect the final holdout.
5. **Freeze the candidate.** Freeze the signal definition, parameters, costs, sizing, stop/exit rules, and data-cleaning policy before the final holdout is opened.
6. **Untouched holdout.** Evaluate once on later unseen data, then repeat across separate market regimes and an independent source. A failure means return to research with a new holdout period; do not relabel the failed holdout as training data and keep claiming independent confirmation.
7. **Paper-trading gate.** Only after the holdout passes should the exact frozen model be run in paper trading using live-observed bid/ask and broker execution conditions. Paper results are a further validation stage, not proof of future profit.

## Candidate acceptance checklist

These are conservative project governance thresholds, not universal laws and not claims that a strategy will be profitable:

- Positive net expectancy after all modeled costs in every untouched test segment, with the aggregate confidence interval assessed rather than relying only on a point estimate.
- Profit factor above 1.10 on the untouched aggregate, with no single trade or short period responsible for most of the profit.
- At least 100 closed trades across the untouched evaluation; otherwise mark the result **insufficient evidence**, not a pass.
- At least 70% of sufficiently sampled chronological test folds positive; disclose every fold and regime, not only the average.
- Maximum drawdown within a risk limit fixed before testing; report absolute and percentage drawdown.
- Results remain positive under a predeclared adverse-cost stress test (at least 1.5x the base spread/slippage assumptions); if they do not, mark execution-fragile.
- No material dependence on one feed, one session, one direction, one parameter setting, or one volatility regime.
- Compare against no-trade and a relevant passive/simple baseline using the same dates and disclose differences in exposure.

A candidate that misses any hard gate is not approved. Thresholds may be revised only prospectively, with a documented rationale, never after seeing a failed holdout.

## Required report for every candidate

Report: exact data source and date range; candle count and gaps; parameter provenance; signal count; closed trades; net return; expectancy per trade; profit factor; win rate; average win/loss; max drawdown; exposure/time in market; fold-by-fold returns; regime attribution; baseline comparison; base and stressed execution costs; and uncertainty/limitations.

## What to prioritize next

- Resolve the feed mismatch and obtain a longer, trustworthy dataset before more parameter tuning.
- Add Exness-specific execution data only from verified platform exports; do not infer historical spreads from advertised minimum spreads.
- Replace raw high-frequency triggers with fewer, better-defined setups and explicit invalidation/exit logic, but evaluate each change as a new hypothesis.
- Test whether regime/context filters improve net out-of-sample expectancy without merely suppressing trade count or overfitting a small sample.
- Treat ML as optional: it earns a place only if it beats simpler rules after nested validation and execution costs.

## Safety boundary

This repository is an offline research and backtesting toolkit. No live orders, broker login, or automatic capital deployment are enabled. No backtest result is a promise or forecast of profit. A strategy must not be promoted because it is the least negative candidate.

## Automated gate

The implementation is documented in [`PROFITABILITY_GATE.md`](PROFITABILITY_GATE.md). It is deliberately fail-closed: missing confidence-bound evidence, inadequate trade count, unstable folds, or negative stressed-cost results cannot pass.
