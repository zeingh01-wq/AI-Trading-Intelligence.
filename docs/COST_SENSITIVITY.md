# Execution-cost sensitivity

`run_cost_sensitivity` reruns one frozen multi-timeframe decision stream under several execution-cost multipliers. It does not regenerate signals, alter strategy parameters, or select a best multiplier.

Default multipliers are:

- `0.0`: frictionless diagnostic only; never a realistic performance estimate.
- `1.0`: supplied base fee, spread, and slippage assumptions.
- `1.5` and `2.0`: joint cost stress scenarios.

The report keeps trade count, return, drawdown, win rate, and profit factor for each scenario. Because decisions are frozen, costs should not change the signal count; they can change realized PnL and therefore later cash-based position sizing.

## Important limitations

This is a sensitivity analysis of the existing simplified percentage-quantity simulator. It is not yet integrated with broker-specific XAUUSD contract size, tick value, lot step, minimum lot, margin, swaps, or variable spread. Do not interpret any scenario as a broker-accurate result. Use official broker specifications and licensed broker-matched historical data before drawing conclusions.

## Python use

```python
from trading_intelligence.cost_sensitivity import run_cost_sensitivity

report = run_cost_sensitivity(candles, decisions)
print(report["scenarios"])
````
