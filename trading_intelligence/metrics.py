"""Performance diagnostics for completed offline backtests.

Metrics describe historical simulation results; they are not forecasts.
"""
from math import sqrt, isfinite


def _safe_ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def evaluate_performance(result, candles, periods_per_year=252):
    """Return trade, risk-adjusted, and simple benchmark diagnostics."""
    if not candles:
        raise ValueError("At least one candle is required")
    if periods_per_year <= 0:
        raise ValueError("periods_per_year must be positive")

    trades = list(result.trades)
    pnls = [float(t.pnl) for t in trades]
    if any(not isfinite(x) for x in pnls):
        raise ValueError("Trade PnL contains non-finite values")

    wins = [x for x in pnls if x > 0]
    losses = [x for x in pnls if x < 0]
    gross_profit, gross_loss = sum(wins), -sum(losses)
    expectancy = sum(pnls) / len(pnls) if pnls else 0.0
    avg_win = sum(wins) / len(wins) if wins else None
    avg_loss = sum(losses) / len(losses) if losses else None

    equity = [float(p["equity"]) for p in result.equity_curve]
    if any(not isfinite(x) or x <= 0 for x in equity):
        raise ValueError("Equity curve must contain finite positive values")
    returns = [(equity[i] / equity[i-1]) - 1
               for i in range(1, len(equity)) if equity[i-1] > 0]
    sharpe = None
    if len(returns) > 1:
        mean = sum(returns) / len(returns)
        variance = sum((x - mean) ** 2 for x in returns) / (len(returns) - 1)
        deviation = sqrt(variance)
        if deviation > 0:
            sharpe = mean / deviation * sqrt(periods_per_year)

    first_close = float(candles[0].close)
    last_close = float(candles[-1].close)
    buy_hold_return = (last_close / first_close - 1) * 100 if first_close > 0 else None

    return {
        "closed_trades": len(trades),
        "expectancy_per_trade": expectancy,
        "average_win": avg_win,
        "average_loss": avg_loss,
        "payoff_ratio": _safe_ratio(avg_win, abs(avg_loss)) if avg_win is not None and avg_loss is not None else None,
        "profit_factor": _safe_ratio(gross_profit, gross_loss) if gross_loss else (None if gross_profit else 0.0),
        "win_rate_pct": len(wins) / len(trades) * 100 if trades else 0.0,
        "sharpe_ratio_annualized": sharpe,
        "max_drawdown_pct": float(result.max_drawdown_pct),
        "strategy_return_pct": float(result.total_return_pct),
        "buy_and_hold_return_pct": buy_hold_return,
        "no_trade_return_pct": 0.0,
        "periods_per_year_assumption": periods_per_year,
        "warnings": [
            "Annualized Sharpe depends on the chosen bar frequency and periods_per_year.",
            "Buy-and-hold benchmark excludes spread, fees, slippage, and financing.",
            "Open positions are marked to market; only closed trades contribute to trade statistics.",
            "A small sample or synthetic data cannot establish a strategy edge."
        ]
    }
