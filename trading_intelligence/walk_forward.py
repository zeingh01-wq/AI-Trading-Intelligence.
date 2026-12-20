"""Rolling out-of-sample evaluation for frozen strategy hypotheses.

Strategy parameters are supplied before evaluation and are never optimized on
validation/test folds here. Signals are calculated causally on the full ordered
series, then only the test window is simulated. The immediately preceding bar
is retained solely so its completed-bar signal can execute at the first test
bar's open. Regime attribution uses only history available through each fold's
test end and labels trades at their entry candle.
"""
from statistics import mean, median

from .metrics import evaluate_performance
from .regime_performance import summarize_regime_performance
from .signal_backtest import run_signal_backtest
from .strategy_registry import STRATEGY_REGISTRY, generate_registered_signals


def evaluate_walk_forward(candles, train_size, test_size, step_size=None,
                          strategy_names=None, strategy_parameters=None,
                          initial_cash=10000.0, fee_rate=0.001,
                          slippage_rate=0.0005, risk_fraction=0.01,
                          stop_loss_pct=0.05, take_profit_pct=0.10,
                          periods_per_year=252, regime_min_sample_warning=30):
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = test_size if step_size is None else step_size
    if step <= 0:
        raise ValueError("step_size must be positive")
    if regime_min_sample_warning < 1:
        raise ValueError("regime_min_sample_warning must be positive")
    if len(candles) < train_size + test_size:
        raise ValueError("Not enough candles for one walk-forward fold")

    names = list(STRATEGY_REGISTRY) if strategy_names is None else list(strategy_names)
    if not names or len(names) != len(set(names)):
        raise ValueError("Provide unique strategy names")
    params = strategy_parameters or {}
    fold_starts = list(range(train_size, len(candles) - test_size + 1, step))
    if not fold_starts:
        raise ValueError("No complete out-of-sample folds available")

    # Each strategy's signal at index i uses candle data no later than i.
    all_signals = {
        name: generate_registered_signals(candles, name, **params.get(name, {}))
        for name in names
    }
    reports = {}
    for name in names:
        folds = []
        for fold_number, test_start in enumerate(fold_starts, start=1):
            test_end = test_start + test_size
            # Include one pre-test candle for next-open execution of its signal.
            context_start = test_start - 1
            window_candles = candles[context_start:test_end]
            window_signals = all_signals[name][context_start:test_end]
            result = run_signal_backtest(
                window_candles, window_signals, initial_cash, fee_rate,
                slippage_rate, risk_fraction, stop_loss_pct, take_profit_pct)
            test_candles = candles[test_start:test_end]
            performance = evaluate_performance(result, test_candles, periods_per_year)

            # Keep causal warm-up history, but attribute only this fold's trades.
            regime_attribution = summarize_regime_performance(
                candles[:test_end], result.trades,
                initial_equity=initial_cash,
                min_sample_warning=regime_min_sample_warning,
            )
            folds.append({
                "fold": fold_number,
                "train_start": candles[test_start-train_size].timestamp,
                "train_end": candles[test_start-1].timestamp,
                "test_start": candles[test_start].timestamp,
                "test_end": candles[test_end-1].timestamp,
                "performance": performance,
                "per_regime_trade_attribution": regime_attribution,
                "trades": result.trade_rows(),
                "equity_curve": result.equity_curve[1:],
            })
        returns = [f["performance"]["strategy_return_pct"] for f in folds]
        drawdowns = [f["performance"]["max_drawdown_pct"] for f in folds]
        reports[name] = {
            "label": STRATEGY_REGISTRY[name]["label"],
            "family": STRATEGY_REGISTRY[name]["family"],
            "folds": folds,
            "aggregate": {
                "fold_count": len(folds),
                "mean_test_return_pct": mean(returns),
                "median_test_return_pct": median(returns),
                "positive_test_folds": sum(x > 0 for x in returns),
                "total_closed_trades": sum(f["performance"]["closed_trades"] for f in folds),
                "mean_max_drawdown_pct": mean(drawdowns),
            },
        }
    return {
        "strategies": reports,
        "protocol": {
            "train_size": train_size,
            "test_size": test_size,
            "step_size": step,
            "folds_are_chronological": True,
            "test_windows_are_not_used_for_parameter_selection": True,
            "parameters_are_frozen_inputs_not_optimized_here": True,
            "signals_use_only_current_or_prior_completed_candles": True,
            "first_test_signal_execution_uses_next_bar_open": True,
            "regime_labels_use_only_causal_history_through_each_test_end": True,
            "regime_attribution_is_fold_local_and_does_not_filter_trades": True,
            "regime_minimum_sample_warning": regime_min_sample_warning,
            "same_cost_and_risk_assumptions_for_all_strategies": True,
            "warning": "Repeated rolling folds are research evidence, not a guarantee; reserve a final untouched holdout and use real market data. Per-regime fold samples may be too small for conclusions."
        },
    }
