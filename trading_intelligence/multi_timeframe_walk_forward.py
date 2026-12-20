"""Rolling out-of-sample evaluation for the frozen multi-timeframe baseline."""
from statistics import mean, median

from .metrics import evaluate_performance
from .multi_timeframe import analyze_multi_timeframe
from .multi_timeframe_backtest import run_multi_timeframe_backtest


def evaluate_multi_timeframe_walk_forward(
    h4, h1, m15, m5, warmup_size, test_size, step_size=None,
    strategy_parameters=None, initial_cash=10000.0,
    fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
    risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    periods_per_year=252 * 23 * 12,
):
    """Evaluate frozen rules on sequential test windows; no parameter fitting.

    Warmup history supplies causal context only. Each test fold starts flat;
    the last warmup signal is deliberately not carried into the test position.
    """
    if warmup_size <= 0 or test_size <= 0:
        raise ValueError("warmup_size and test_size must be positive")
    step = test_size if step_size is None else step_size
    if step <= 0:
        raise ValueError("step_size must be positive")
    if len(m5) < warmup_size + test_size:
        raise ValueError("Not enough M5 candles for one complete test fold")

    params = dict(strategy_parameters or {})
    decisions = analyze_multi_timeframe(h4, h1, m15, m5, **params)
    starts = list(range(warmup_size, len(m5) - test_size + 1, step))
    if not starts:
        raise ValueError("No complete out-of-sample test folds available")

    folds = []
    for number, start in enumerate(starts, 1):
        end = start + test_size
        test_candles = m5[start:end]
        test_decisions = decisions[start:end]
        result = run_multi_timeframe_backtest(
            test_candles, test_decisions,
            initial_cash=initial_cash, fee_rate=fee_rate,
            spread_bps=spread_bps, slippage_bps=slippage_bps,
            risk_fraction=risk_fraction, stop_loss_pct=stop_loss_pct,
            take_profit_pct=take_profit_pct,
        )
        performance = evaluate_performance(
            result, test_candles, periods_per_year=periods_per_year
        )
        folds.append({
            "fold": number,
            "warmup_start": m5[start - warmup_size].timestamp,
            "warmup_end": m5[start - 1].timestamp,
            "test_start": test_candles[0].timestamp,
            "test_end": test_candles[-1].timestamp,
            "performance": performance,
            "trades": result.trade_rows(),
        })

    returns = [fold["performance"]["strategy_return_pct"] for fold in folds]
    drawdowns = [fold["performance"]["max_drawdown_pct"] for fold in folds]
    return {
        "folds": folds,
        "aggregate": {
            "fold_count": len(folds),
            "mean_test_return_pct": mean(returns),
            "median_test_return_pct": median(returns),
            "positive_test_folds": sum(value > 0 for value in returns),
            "total_closed_trades": sum(
                fold["performance"]["closed_trades"] for fold in folds
            ),
            "mean_max_drawdown_pct": mean(drawdowns),
        },
        "protocol": {
            "warmup_size": warmup_size,
            "test_size": test_size,
            "step_size": step,
            "chronological_non_overlapping_test_windows": True,
            "parameters_are_frozen_not_optimized": True,
            "warmup_is_context_only": True,
            "each_fold_starts_flat": True,
            "no_warmup_signal_is_executed_in_test": True,
            "decisions_use_only_completed_bars": True,
            "orders_execute_next_m5_open": True,
            "same_cost_assumptions_across_folds": True,
            "warning": (
                "Small fold trade counts and a short sample are weak evidence. "
                "Reserve a later untouched holdout and validate broker costs."
            ),
        },
    }
