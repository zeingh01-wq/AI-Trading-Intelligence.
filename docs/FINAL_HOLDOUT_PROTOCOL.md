# Final chronological holdout protocol

## Reservation used by the long-history workflow

The long-history runner now divides the downloaded chronological M5 dataset once:

- First 80%: development and walk-forward diagnostics.
- Latest 20%: final holdout reservation, marked RESERVED_NOT_EVALUATED.

The runner must not generate indicators/signals, backtest, rank candidates, tune parameters, or calculate performance metrics on the reserved segment. It records only the boundary timestamps and bar count so the reservation can be audited. Full-feed file hashing and mechanical feed-quality diagnostics are provenance checks, not strategy evaluation.

## Rules before opening the holdout

1. Resolve data-source and session-calendar issues; do not pool feeds that fail the consistency gate.
2. Complete candidate screening and any model/parameter selection using development data only.
3. Select one candidate, freeze its exact signal code/version, parameters, risk sizing, stop/exit rules, cost model, and missing-data policy.
4. Predeclare the acceptance thresholds, adverse-cost scenarios, bootstrap block lengths, resample count, and analysis report.
5. Verify broker-specific execution data. Dukascopy bid candles with fixed spread assumptions are not Exness account execution history.
6. Open the holdout once. Do not use its result to revise the candidate and then report the same period as untouched.
7. If it fails, return to development and obtain a later, newly reserved holdout before another confirmatory claim.

## Statistical evidence

Compute combined holdout metrics from the combined chronological trade and equity series, not by averaging fold returns. Compute the expectancy interval from chronological net trade PnL using the documented circular moving-block bootstrap. Predeclare and report block-length sensitivity; the lower confidence bound must be positive under the predeclared procedure. The interval does not correct multiple testing or nonstationarity.

## Important boundary

The 80/20 split is a reservation policy for the long-history workflow, not proof that the dataset is independent, complete, correctly licensed, or broker-representative. The holdout remains untested until a candidate is frozen and the separate one-time evaluation is deliberately run. No strategy currently has approval for paper or live trading.
