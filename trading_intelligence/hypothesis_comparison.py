"""Independent comparison of directional rule-based hypotheses."""
from datetime import timedelta

from .metrics import evaluate_performance
from .hypotheses import HYPOTHESIS_REGISTRY, generate_hypothesis_signals
from .multi_timeframe_backtest import run_multi_timeframe_backtest
from .timeframes import _utc


def compare_hypotheses(
    candles, hypothesis_names=None, parameters=None,
    initial_cash=10000.0, fee_rate=0.0005,
    spread_bps=2.0, slippage_bps=1.0,
    risk_fraction=0.01, stop_loss_pct=0.005,
    take_profit_pct=0.01, periods_per_year=252 * 23 * 12,
):
    """Run every selected hypothesis separately under identical assumptions."""
    if not candles:
        raise ValueError("At least one candle is required")
    names = list(HYPOTHESIS_REGISTRY) if hypothesis_names is None else list(hypothesis_names)
    if not names or len(names) != len(set(names)):
        raise ValueError("Provide unique hypothesis names")
    params = parameters or {}
    decisions_by_name = {}
    reports = {}
    for name in names:
        signals = generate_hypothesis_signals(candles, name, **params.get(name, {}))
        decisions = []
        for candle, signal in zip(candles, signals):
            if signal == 1:
                action = "BUY"
            elif signal == -1 and name in ("quant_sma_crossover", "quant_rsi_reversion"):
                action = "EXIT"
            elif signal == -1:
                action = "SELL"
            else:
                action = "WAIT"
            decisions.append({
                "decision_time": (_utc(candle.timestamp) + timedelta(minutes=5)).isoformat(),
                "action": action,
            })
        result = run_multi_timeframe_backtest(
            candles, decisions, initial_cash=initial_cash,
            fee_rate=fee_rate, spread_bps=spread_bps,
            slippage_bps=slippage_bps, risk_fraction=risk_fraction,
            stop_loss_pct=stop_loss_pct, take_profit_pct=take_profit_pct,
        )
        diagnostics = evaluate_performance(
            result, candles, periods_per_year=periods_per_year
        )
        reports[name] = {
            "family": HYPOTHESIS_REGISTRY[name]["family"],
            "label": HYPOTHESIS_REGISTRY[name]["label"],
            "signal_counts": {
                "buy": sum(value == 1 for value in signals),
                "sell": sum(value == -1 for value in signals),
                "wait": sum(value == 0 for value in signals),
            },
            "initial_cash": result.initial_cash,
            "final_equity": result.final_equity,
            "total_return_pct": result.total_return_pct,
            "max_drawdown_pct": result.max_drawdown_pct,
            "closed_trades": len(result.trades),
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
            "diagnostics": diagnostics,
            "trades": result.trade_rows(),
        }
    return {
        "hypotheses": reports,
        "protocol": {
            "independent_runs": True,
            "same_cost_and_risk_assumptions": True,
            "signals_execute_next_m5_open": True,
            "parameters_are_frozen_inputs": True,
            "no_ensemble_or_parameter_optimization": True,
            "warning": (
                "Full-sample comparison is exploratory only. Select nothing "
                "without chronological out-of-sample and untouched holdout tests."
            ),
        },
    }
