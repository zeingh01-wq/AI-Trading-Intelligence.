# Profitability gate implementation

The pure function in trading_intelligence/profitability_gate.py evaluates a frozen candidate against already-computed chronological holdout metrics. It does not search parameters, tune thresholds, create signals, or select a candidate.

A candidate passes only when all of the following are evidenced:
- At least 100 closed trades across the supplied holdout folds.
- At least 70% of folds have both positive net return and positive expectancy.
- Combined-holdout net return, trade expectancy, and profit factor meet positive / 1.10 minimum requirements.
- Worst fold drawdown remains under an explicitly supplied predeclared limit.
- Every supplied adverse-cost scenario remains positive.
- A separately computed lower confidence bound for expectancy is supplied and greater than zero.

The combined-holdout return, expectancy, and profit factor must be calculated from the combined chronological holdout trade/equity series. Do not add or average fold returns to manufacture an aggregate metric. The confidence interval is intentionally not calculated by this helper: its statistical method, resampling unit, and assumptions must be documented separately.

Missing evidence results in FAIL, never an optimistic default. A PASS is a research acceptance result only and does not authorize paper or live trading.


## Current public-sample workflow status

The automated public-sample research report now includes a separate
`profitability_gate` object with status `NOT_EVALUABLE`. This is deliberate:
the downloaded sample is exploratory, does not provide a separately frozen
final holdout, does not establish verified Exness execution costs/feed parity,
and does not provide a dependence-aware lower confidence bound for expectancy.
Walk-forward folds are useful diagnostics but are not silently relabeled as the
final holdout. The workflow therefore cannot authorize paper or live trading.


## Dependence-aware confidence interval

The project now provides a circular moving-block bootstrap for ordered net trade PnL in [CONFIDENCE_INTERVALS.md](CONFIDENCE_INTERVALS.md). It preserves contiguous trade blocks and returns expectancy_ci_lower_bound. Only calculate this from the combined, genuinely untouched final-holdout trade sequence, with block length and sensitivity settings predeclared. The helper does not correct multiple-testing bias or a contaminated holdout.

## Final holdout reservation

The long-history workflow now reserves the latest chronological 20% and labels it RESERVED_NOT_EVALUATED. Development walk-forward and descriptive strategy metrics use only the first 80%. See [FINAL_HOLDOUT_PROTOCOL.md](FINAL_HOLDOUT_PROTOCOL.md). A reservation is not an evaluation; the profitability gate remains NOT_EVALUABLE until a frozen candidate is tested once on that segment with broker-representative costs and complete statistical evidence.
