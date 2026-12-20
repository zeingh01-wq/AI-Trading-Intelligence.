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
