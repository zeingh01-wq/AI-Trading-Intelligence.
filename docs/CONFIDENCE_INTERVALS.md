# Dependence-aware expectancy confidence interval

The function trading_intelligence.confidence_intervals.moving_block_bootstrap_expectancy estimates a percentile confidence interval for mean net PnL per closed trade from a chronologically ordered trade sequence.

## Method

- Circular moving-block bootstrap, preserving the order of trades inside each sampled block.
- Default block length is round(n ** (1/3)); this is a transparent starting rule, not a universally optimal choice.
- 5,000 resamples by default, fixed seed for reproducibility, 95% percentile interval.
- The function returns the lower bound in expectancy_ci_lower_bound, which can be passed to the profitability gate only when it was computed from the combined, untouched holdout trade sequence.

## Mandatory interpretation

1. Feed net PnL after the exact spread, slippage, commission, and financing assumptions being evaluated.
2. Preserve strict chronological trade order. Never shuffle individual trades.
3. Predeclare block length and bootstrap settings before opening the final holdout.
4. Report sensitivity at predeclared block lengths (for example 1, default, and 2x default). A pass must not depend on selecting the most favorable interval.
5. This percentile interval is an approximate dependence-aware diagnostic. It does not correct strategy-selection bias, data snooping, nonstationarity, or a contaminated holdout.
6. Do not calculate it on development folds and relabel it as final-holdout evidence.

The function is intentionally separate from profitability_gate; the gate consumes the lower bound but does not decide the statistical method. No strategy is approved by adding this utility. A positive lower bound is only one required condition among the predeclared gates.
