"""Execution-cost sensitivity analysis for multi-timeframe strategy research.

This module reruns a frozen decision stream under explicit execution-cost
scenarios. It never changes signals or tunes strategy parameters.
"""
from .multi_timeframe_backtest import run_multi_timeframe_backtest


def run_cost_sensitivity(candles, decisions, *, initial_cash=10000.0,
                         risk_fraction=0.01, stop_loss_pct=0.005,
                         take_profit_pct=0.01, fee_rate=0.0005,
                         spread_bps=2.0, slippage_bps=1.0,
                         stress_multipliers=(0.0, 1.0, 1.5, 2.0)):
    """Return comparable results for zero/base/stressed execution costs.

    Multipliers apply to fee, spread, and slippage together. A zero multiplier
    is a frictionless diagnostic only, never a realistic performance claim.
    """
    multipliers = tuple(float(x) for x in stress_multipliers)
    if not multipliers or any(x < 0 for x in multipliers):
        raise ValueError("stress_multipliers must be a non-empty sequence >= 0")
    if len(set(multipliers)) != len(multipliers):
        raise ValueError("stress_multipliers must be unique")

    rows = []
    for multiplier in multipliers:
        result = run_multi_timeframe_backtest(
            candles, decisions, initial_cash=initial_cash,
            risk_fraction=risk_fraction, stop_loss_pct=stop_loss_pct,
            take_profit_pct=take_profit_pct,
            fee_rate=fee_rate * multiplier,
            spread_bps=spread_bps * multiplier,
            slippage_bps=slippage_bps * multiplier,
        )
        rows.append({
            "cost_multiplier": multiplier,
            "final_equity": result.final_cash,
            "return_pct": result.total_return_pct,
            "max_drawdown_pct": result.max_drawdown_pct,
            "trade_count": len(result.trades),
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
        })

    base = next((row for row in rows if row["cost_multiplier"] == 1.0), None)
    zero = next((row for row in rows if row["cost_multiplier"] == 0.0), None)
    return {
        "method": "frozen_signals_cost_multiplier_sensitivity",
        "base_costs": {
            "fee_rate": fee_rate,
            "spread_bps": spread_bps,
            "slippage_bps": slippage_bps,
        },
        "base_case": base,
        "zero_cost_diagnostic": zero,
        "scenarios": rows,
        "warning": (
            "Sensitivity is conditional on the supplied fixed decisions. "
            "It is not a broker-calibrated execution model or proof of edge."
        ),
    }
