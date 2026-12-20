# Multi-timeframe walk-forward evaluation

`evaluate_multi_timeframe_walk_forward` applies the frozen H4/H1/M15/M5 rule set to sequential out-of-sample M5 windows.

- All decisions are calculated causally on the ordered series; higher-timeframe bars are only visible after close.
- Earlier bars provide warmup context. They are not used to optimize parameters.
- Each test fold starts with no open position. The signal on the last warmup bar is intentionally not executed at the first test open.
- Orders from decisions inside a test fold execute no earlier than the next M5 open.
- Test windows are chronological and non-overlapping by default.
- Costs and risk assumptions remain identical across folds.

This is a frozen-rule evaluation, not machine-learning training or parameter optimization. The folds are not a substitute for a final untouched holdout. Short test windows and low trade counts are weak statistical evidence.
