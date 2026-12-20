"""Long-history XAUUSD research using a single, explicitly identified Dukascopy bid feed."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.multi_timeframe import analyze_multi_timeframe
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest
from trading_intelligence.multi_timeframe_walk_forward import evaluate_multi_timeframe_walk_forward
from trading_intelligence.metrics import evaluate_performance
from trading_intelligence.timeframes import resample_candles


def main():
    out = ROOT / "research_output"
    source = out / "dukascopy_xauusd_m5_long.csv"
    if not source.exists():
        raise FileNotFoundError(source)
    raw_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    loaded = load_xauusd_csv(source, "5m")
    m5 = loaded["candles"]
    m15 = resample_candles(m5, "5m", "15m")
    h1 = resample_candles(m5, "5m", "1h")
    h4 = resample_candles(m5, "5m", "4h")
    decisions = analyze_multi_timeframe(h4, h1, m15, m5)

    # Fixed rules and chronological, non-overlapping evaluation windows.
    # No parameter search or selection is performed on these test folds.
    warmup, test = 100000, 40000
    scenarios = {
        "base": {"fee_rate": 0.0005, "spread_bps": 2.0, "slippage_bps": 1.0},
        "stress_1_5x": {"fee_rate": 0.0005, "spread_bps": 3.0, "slippage_bps": 1.5},
        "stress_2x": {"fee_rate": 0.0005, "spread_bps": 4.0, "slippage_bps": 2.0},
    }
    walk = {}
    for name, costs in scenarios.items():
        walk[name] = evaluate_multi_timeframe_walk_forward(
            h4, h1, m15, m5, warmup_size=warmup,
            test_size=test, step_size=test, **costs,
            risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
        )

    # Full-period baseline is descriptive only; walk-forward is the main evidence.
    base = run_multi_timeframe_backtest(
        m5, decisions, initial_cash=10000.0,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    full_metrics = evaluate_performance(base, m5, periods_per_year=252 * 23 * 12)
    report = {
        "instrument": "XAUUSD",
        "source": {
            "provider": "Dukascopy public historical feed",
            "retrieval_tool": "dukascopy-node@1.52.0",
            "price_side": "bid",
            "timeframe": "M5",
            "period_requested_utc": ["2010-01-01", "2026-01-01"],
            "timestamp_convention": "candle open",
            "timezone": "UTC",
            "sha256": raw_sha,
            "source_data_license": "Not inferred from downloader software license; verify provider terms.",
        },
        "data": {
            "m5_bars": len(m5), "m15_bars": len(m15),
            "h1_bars": len(h1), "h4_bars": len(h4),
            "first_m5": m5[0].timestamp, "last_m5": m5[-1].timestamp,
            "mechanical_gap_count": loaded["quality"]["gap_count"],
            "mechanical_missing_bar_count": loaded["quality"]["missing_bar_count"],
            "gap_warning": loaded["quality"]["warning"],
        },
        "frozen_method": {
            "rule": "H4/H1 SMA trend + M15 prior-range breakout + M5 fresh SMA crossover",
            "parameters": {"trend_fast": 10, "trend_slow": 30, "breakout_lookback": 20,
                           "trigger_fast": 5, "trigger_slow": 13},
            "execution": "next M5 open; OHLC stop/target ambiguity handled conservatively",
            "walk_forward": {"warmup_bars": warmup, "test_bars": test,
                             "non_overlapping_test_windows": True, "parameter_search": False},
        },
        "full_period_descriptive_only": {
            "return_pct": full_metrics["strategy_return_pct"],
            "max_drawdown_pct": full_metrics["max_drawdown_pct"],
            "closed_trades": full_metrics["closed_trades"],
            "profit_factor": full_metrics["profit_factor"],
            "expectancy_per_trade": full_metrics["expectancy_per_trade"],
        },
        "walk_forward_by_cost_scenario": walk,
        "profitability_gate": {
            "status": "NOT_EVALUABLE",
            "candidate_approved": False,
            "reason": "This is a development/validation history, not a separately reserved final holdout; broker-specific historical execution costs and a dependence-aware expectancy confidence bound remain unavailable.",
            "warning": "No strategy is approved for paper or live trading by this report.",
        },
        "limitations": [
            "Dukascopy bid candles are not the user's Exness account execution history.",
            "Fixed spread/slippage scenarios do not reproduce historical variable bid/ask spreads.",
            "Swap, financing, margin, market impact, and account-currency conversion are not fully modeled.",
            "A single provider is not independent-source replication.",
            "Walk-forward folds are evidence for development, not a final untouched holdout.",
        ],
    }
    (out / "long_history_research_summary.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
    )
    print(json.dumps({
        "data": report["data"],
        "full_period_descriptive_only": report["full_period_descriptive_only"],
        "walk_forward": {
            name: value["aggregate"] for name, value in walk.items()
        },
        "profitability_gate": report["profitability_gate"],
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
