"""Descriptive per-entry-regime trade diagnostics.

Trades execute at the entry candle open, so attribution uses the immediately preceding
completed candle (the signal candle), never the still-forming entry candle.
This is attribution only: it does not filter, modify, or optimize signals.
Each regime is treated as a separate diagnostic sub-ledger starting at the
same stated reference equity; its return/drawdown are not additive portfolio
returns and should not be compared as a portfolio allocation result.
"""
from math import sqrt
from .market_regime import classify_market_regimes


def summarize_regime_performance(candles, trades, *, initial_equity=10000.0,
                                 min_sample_warning=30):
    if initial_equity <= 0:
        raise ValueError("initial_equity must be positive")
    if min_sample_warning < 1:
        raise ValueError("min_sample_warning must be positive")

    labels = classify_market_regimes(candles)
    timestamp_to_index = {str(item["timestamp"]): i for i, item in enumerate(labels)}
    candle_counts = {}
    for item in labels:
        name = item["regime"]
        candle_counts[name] = candle_counts.get(name, 0) + 1

    grouped = {}
    unmatched = 0
    for trade in sorted(trades, key=lambda item: str(item.entry_time)):
        entry_index = timestamp_to_index.get(str(trade.entry_time))
        # Entry fills occur at this candle open. Its OHLC close is not yet
        # known; use only the prior completed candle to avoid look-ahead.
        if entry_index is None or entry_index == 0:
            unmatched += 1
            continue
        regime = labels[entry_index - 1]["regime"]
        grouped.setdefault(regime, []).append(float(trade.pnl))

    report = {}
    for regime in sorted(set(candle_counts) | set(grouped)):
        pnls = grouped.get(regime, [])
        equity = float(initial_equity)
        peak = equity
        max_drawdown = 0.0
        returns = []
        for pnl in pnls:
            prior = equity
            equity += pnl
            if prior > 0:
                returns.append(pnl / prior)
            peak = max(peak, equity)
            if peak > 0:
                max_drawdown = max(max_drawdown, (peak - equity) / peak * 100)

        wins = [p for p in pnls if p > 0]
        losses = [-p for p in pnls if p < 0]
        gross_profit, gross_loss = sum(wins), sum(losses)
        sharpe = None
        if len(returns) > 1:
            avg = sum(returns) / len(returns)
            variance = sum((value - avg) ** 2 for value in returns) / (len(returns) - 1)
            deviation = variance ** 0.5
            if deviation:
                sharpe = avg / deviation * sqrt(len(returns))
        count = len(pnls)
        report[regime] = {
            "candles": candle_counts.get(regime, 0),
            "trades": count,
            "sample_status": "insufficient_sample" if count < min_sample_warning else "descriptive_only",
            "net_pnl": sum(pnls),
            "return_pct_of_reference_equity": (sum(pnls) / initial_equity) * 100,
            "expectancy_per_trade": sum(pnls) / count if count else None,
            "profit_factor": gross_profit / gross_loss if gross_loss else (None if gross_profit else 0.0),
            "win_rate_pct": len(wins) / count * 100 if count else 0.0,
            "max_drawdown_pct_of_regime_subledger": max_drawdown,
            "trade_sharpe_unannualized": sharpe,
            "warning": (
                "Regime-at-entry attribution only; not a regime-filter backtest. "
                "Sub-ledger metrics are not additive and Sharpe is not annualized."
            ),
        }
    return {
        "method": "regime label on immediately preceding completed candle before entry open; attribution only",
        "initial_reference_equity": float(initial_equity),
        "minimum_sample_for_descriptive_label": min_sample_warning,
        "unmatched_trades": unmatched,
        "regimes": report,
        "warning": (
            "Small samples are inconclusive. This report does not prove that "
            "regime filtering improves performance; compare a frozen filter "
            "against the unchanged baseline on untouched out-of-sample data."
        ),
    }
