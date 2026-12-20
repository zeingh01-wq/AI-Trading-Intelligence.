"""Conservative acceptance gate for frozen, unseen trading research candidates."""
import math


def _finite(value):
    return isinstance(value, (int, float)) and math.isfinite(value)


def assess_profitability_gate(
    folds,
    stress_scenarios,
    *,
    aggregate_net_return_pct=None,
    aggregate_expectancy_per_trade=None,
    aggregate_profit_factor=None,
    expectancy_ci_lower_bound=None,
    max_drawdown_limit_pct=None,
    min_trades=100,
    min_positive_fold_ratio=0.70,
    min_profit_factor=1.10,
):
    """Assess precomputed holdout results; this function never tunes a strategy.

    Aggregate metrics must be calculated from the combined chronological
    holdout trade/equity series, not by adding or averaging fold returns.
    The confidence bound must come from a separately documented procedure.
    """
    if not isinstance(folds, list) or not folds:
        raise ValueError("folds must be a non-empty list")
    if not isinstance(stress_scenarios, list) or not stress_scenarios:
        raise ValueError("stress_scenarios must be a non-empty list")
    if not _finite(max_drawdown_limit_pct) or not 0 < max_drawdown_limit_pct < 100:
        raise ValueError("max_drawdown_limit_pct must be explicitly set between 0 and 100")
    for name, value in (
        ("aggregate_net_return_pct", aggregate_net_return_pct),
        ("aggregate_expectancy_per_trade", aggregate_expectancy_per_trade),
        ("aggregate_profit_factor", aggregate_profit_factor),
    ):
        if not _finite(value):
            raise ValueError(name + " must be supplied as a finite combined-holdout metric")
    if not isinstance(min_trades, int) or min_trades <= 0:
        raise ValueError("min_trades must be a positive integer")
    if not _finite(min_positive_fold_ratio) or not 0 < min_positive_fold_ratio <= 1:
        raise ValueError("min_positive_fold_ratio must be in (0, 1]")
    if not _finite(min_profit_factor) or min_profit_factor <= 1:
        raise ValueError("min_profit_factor must be greater than 1")

    fields = ("net_return_pct", "expectancy_per_trade", "closed_trades", "max_drawdown_pct")
    for index, fold in enumerate(folds):
        if not isinstance(fold, dict) or any(
            key not in fold or not _finite(fold[key]) for key in fields
        ):
            raise ValueError("fold " + str(index) + " is missing finite required metrics")
        if fold["closed_trades"] < 0 or fold["max_drawdown_pct"] < 0:
            raise ValueError("fold " + str(index) + " has invalid count or drawdown")
    for index, scenario in enumerate(stress_scenarios):
        if (not isinstance(scenario, dict) or "net_return_pct" not in scenario
                or not _finite(scenario["net_return_pct"])):
            raise ValueError("stress scenario " + str(index) + " needs finite net_return_pct")

    total_trades = sum(fold["closed_trades"] for fold in folds)
    positive_folds = sum(
        fold["net_return_pct"] > 0 and fold["expectancy_per_trade"] > 0
        for fold in folds
    )
    positive_ratio = positive_folds / len(folds)
    worst_drawdown = max(fold["max_drawdown_pct"] for fold in folds)
    stress_returns = [item["net_return_pct"] for item in stress_scenarios]
    checks = {
        "minimum_trade_count": total_trades >= min_trades,
        "positive_fold_consistency": positive_ratio >= min_positive_fold_ratio,
        "positive_aggregate_return": aggregate_net_return_pct > 0,
        "positive_aggregate_expectancy": aggregate_expectancy_per_trade > 0,
        "profit_factor_threshold": aggregate_profit_factor >= min_profit_factor,
        "drawdown_limit": worst_drawdown <= max_drawdown_limit_pct,
        "adverse_cost_robustness": all(value > 0 for value in stress_returns),
        "expectancy_confidence_bound": (
            _finite(expectancy_ci_lower_bound) and expectancy_ci_lower_bound > 0
        ),
    }
    return {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "metrics": {
            "fold_count": len(folds),
            "total_closed_trades": total_trades,
            "positive_folds": positive_folds,
            "positive_fold_ratio": positive_ratio,
            "aggregate_net_return_pct": aggregate_net_return_pct,
            "aggregate_expectancy_per_trade": aggregate_expectancy_per_trade,
            "aggregate_profit_factor": aggregate_profit_factor,
            "worst_fold_max_drawdown_pct": worst_drawdown,
            "stress_net_returns_pct": stress_returns,
            "expectancy_ci_lower_bound": expectancy_ci_lower_bound,
        },
        "warning": "Research gate only; PASS is not a forecast or authorization for live trading.",
    }
