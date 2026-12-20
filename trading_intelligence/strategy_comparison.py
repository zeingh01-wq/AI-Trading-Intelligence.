"""Run a fair, same-cost comparison of independent signal strategies."""
from .metrics import evaluate_performance
from .signal_backtest import run_signal_backtest
from .strategy_registry import STRATEGY_REGISTRY, generate_registered_signals


def compare_strategies(candles, strategy_names=None, strategy_parameters=None,
                       initial_cash=10000.0, fee_rate=0.001,
                       slippage_rate=0.0005, risk_fraction=0.01,
                       stop_loss_pct=0.05, take_profit_pct=0.10,
                       periods_per_year=252):
    """Compare strategies on the supplied period with identical execution costs.

    This function does not tune parameters and does not split data. Call it
    separately on pre-defined chronological train/validation/test windows;
    never use test results to select parameters.
    """
    if not candles:
        raise ValueError("At least one candle is required")
    names = list(STRATEGY_REGISTRY) if strategy_names is None else list(strategy_names)
    if not names or len(names) != len(set(names)):
        raise ValueError("Provide unique strategy names")
    params = strategy_parameters or {}
    reports = {}
    for name in names:
        signals = generate_registered_signals(candles, name, **params.get(name, {}))
        result = run_signal_backtest(
            candles, signals, initial_cash, fee_rate, slippage_rate,
            risk_fraction, stop_loss_pct, take_profit_pct)
        reports[name] = {
            "label": STRATEGY_REGISTRY[name]["label"],
            "family": STRATEGY_REGISTRY[name]["family"],
            "performance": evaluate_performance(result, candles, periods_per_year),
            "trades": result.trade_rows(),
            "equity_curve": result.equity_curve,
        }
    return {
        "strategies": reports,
        "comparison_rules": {
            "same_initial_cash": initial_cash,
            "same_fee_rate": fee_rate,
            "same_slippage_rate": slippage_rate,
            "same_risk_fraction": risk_fraction,
            "same_stop_loss_pct": stop_loss_pct,
            "same_take_profit_pct": take_profit_pct,
            "signals_execute_next_bar_open": True,
            "parameter_optimization_performed": False,
            "warning": "A comparison on one sample is exploratory, not proof of out-of-sample edge."
        }
    }
