"""Fetch a public, attributed XAUUSD M5 sample and run reproducible MTF research.

This optional research job downloads only at runtime; no third-party market
history is committed to this repository.
"""
import csv
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.metrics import evaluate_performance
from trading_intelligence.multi_timeframe import analyze_multi_timeframe
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest
from trading_intelligence.multi_timeframe_walk_forward import evaluate_multi_timeframe_walk_forward
from trading_intelligence.hypothesis_comparison import compare_hypotheses
from trading_intelligence.ml_hypotheses import evaluate_ml_hypotheses_walk_forward
from trading_intelligence.timeframes import inspect_candle_gaps, resample_candles


DATA_URL = (
    "https://raw.githubusercontent.com/getdata-finance/"
    "xauusd-5m-ohlcv-metals-historical-data/main/XAUUSD_5m.csv"
)
SOURCE_REPOSITORY = (
    "https://github.com/getdata-finance/"
    "xauusd-5m-ohlcv-metals-historical-data"
)


def main():
    out = ROOT / "research_output"
    out.mkdir(exist_ok=True)
    raw_path = out / "public_xauusd_m5_source.csv"
    request = urllib.request.Request(
        DATA_URL, headers={"User-Agent": "AI-Trading-Intelligence-research/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read()
    raw_path.write_bytes(raw)
    source_sha256 = hashlib.sha256(raw).hexdigest()

    loaded = load_xauusd_csv(raw_path, "5m")
    m5 = loaded["candles"]
    m15 = resample_candles(m5, "5m", "15m")
    h1 = resample_candles(m5, "5m", "1h")
    h4 = resample_candles(m5, "5m", "4h")

    decisions = analyze_multi_timeframe(h4, h1, m15, m5)
    hypothesis_comparison = compare_hypotheses(
        m5, fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    ml_walk_forward = evaluate_ml_hypotheses_walk_forward(
        m5, warmup_size=8000, test_size=5000, step_size=5000,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    walk_forward = evaluate_multi_timeframe_walk_forward(
        h4, h1, m15, m5, warmup_size=8000,
        test_size=5000, step_size=5000,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005,
        take_profit_pct=0.01,
    )
    action_counts = {
        action: sum(item["action"] == action for item in decisions)
        for action in ("BUY", "SELL", "WAIT")
    }

    # Scenarios are sensitivity checks, not claims about any particular broker.
    scenarios = {
        "low_cost": {"fee_rate": 0.0002, "spread_bps": 1.0, "slippage_bps": 0.5},
        "base_cost": {"fee_rate": 0.0005, "spread_bps": 2.0, "slippage_bps": 1.0},
        "high_cost": {"fee_rate": 0.0010, "spread_bps": 5.0, "slippage_bps": 2.0},
    }
    results = {}
    for name, costs in scenarios.items():
        result = run_multi_timeframe_backtest(
            m5, decisions, initial_cash=10000.0,
            risk_fraction=0.01, stop_loss_pct=0.005,
            take_profit_pct=0.01, **costs
        )
        diagnostics = evaluate_performance(
            result, m5, periods_per_year=252 * 23 * 12
        )
        results[name] = {
            "costs": costs,
            "initial_cash": result.initial_cash,
            "final_equity": result.final_equity,
            "total_return_pct": result.total_return_pct,
            "max_drawdown_pct": result.max_drawdown_pct,
            "closed_trades": len(result.trades),
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
            "diagnostics": diagnostics,
        }
        rows = result.trade_rows()
        with (out / f"{name}_trades.csv").open("w", newline="", encoding="utf-8") as handle:
            fields = list(rows[0]) if rows else [
                "entry_time", "exit_time", "entry_price", "exit_price",
                "quantity", "pnl", "return_pct", "reason"
            ]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with (out / f"{name}_equity.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "equity"])
            writer.writeheader()
            writer.writerows(result.equity_curve)

    source_times = [m5[0].timestamp, m5[-1].timestamp]
    report = {
        "instrument": "XAUUSD",
        "source": {
            "repository": SOURCE_REPOSITORY,
            "download_url": DATA_URL,
            "license": "MIT (as declared by source repository)",
            "attribution": "GetData",
            "sha256": source_sha256,
            "timestamp_convention": "candle open",
            "timezone": "UTC",
            "volume_type": "tick volume",
            "sample_is_full_history": False,
            "source_file_not_committed": True,
        },
        "data": {
            "m5_bars": len(m5),
            "m15_bars_resampled": len(m15),
            "h1_bars_resampled": len(h1),
            "h4_bars_resampled": len(h4),
            "first_m5_timestamp": source_times[0],
            "last_m5_timestamp": source_times[1],
            "m5_gap_report": inspect_candle_gaps(m5, "5m"),
        },
        "method": {
            "rule": "H4/H1 SMA trend + M15 prior-range breakout + M5 fresh SMA crossover",
            "parameters": {
                "trend_fast": 10, "trend_slow": 30,
                "breakout_lookback": 20,
                "trigger_fast": 5, "trigger_slow": 13,
                "risk_fraction": 0.01,
                "stop_loss_pct": 0.005,
                "take_profit_pct": 0.01,
            },
            "decision_counts": action_counts,
            "execution": "Next M5 open after completed M5 decision; stop-first OHLC ambiguity",
            "annualization_assumption": "252 days x 23 hours x 12 M5 bars; approximate",
        },
        "cost_sensitivity": results,
        "walk_forward_base_cost": walk_forward,
        "rule_based_hypothesis_comparison_base_cost": hypothesis_comparison,
        "machine_learning_walk_forward_base_cost": ml_walk_forward,
        "profitability_gate": {
            "status": "NOT_EVALUABLE",
            "candidate_approved": False,
            "reasons": [
                "This public sample is exploratory and is not a separately frozen final holdout.",
                "The available rolling walk-forward folds have not been reserved as an untouched final evaluation.",
                "Verified Exness historical bid/ask spreads, slippage, swaps, and account-specific contract details are unavailable.",
                "No dependence-aware lower confidence bound for trade expectancy has been computed.",
                "The independent price feeds currently fail the cross-feed consistency gate and must not be pooled.",
            ],
            "required_before_evaluation": [
                "Longer, provenance-verified historical data and an independent-source replication.",
                "A frozen candidate and a later untouched chronological holdout.",
                "Verified broker execution inputs and predeclared adverse-cost scenarios.",
                "A documented dependence-aware uncertainty procedure.",
            ],
            "warning": "NOT_EVALUABLE is not a pass or a claim of profitability; paper/live trading is not authorized.",
        },
        "limitations": [
            "The free public sample is a short evaluation window, not the full history.",
            "The source is a third-party historical sample; it may differ from the user's broker feed.",
            "Resampled higher timeframes use complete contiguous M5 buckets only.",
            "Mechanical gap reports include session closures and require manual interpretation.",
            "Cost scenarios are assumptions, not verified broker quotes.",
            "No XAUUSD contract size, tick value, margin, swap, leverage, or market impact is modeled.",
            "A historical backtest does not prove future profitability.",
            "Rule-based hypothesis full-sample comparisons are exploratory and are not out-of-sample rankings.",
            "ML models are fold-local, but still need a final untouched holdout and independent-source replication.",
        ],
    }
    (out / "research_summary.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "decisions.json").write_text(
        json.dumps(decisions, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "hypothesis_comparison.json").write_text(
        json.dumps(hypothesis_comparison, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "ml_walk_forward.json").write_text(
        json.dumps(ml_walk_forward, indent=2, allow_nan=False), encoding="utf-8"
    )
    print(json.dumps({
        "bars": report["data"],
        "decision_counts": action_counts,
        "cost_sensitivity": {
            key: {k: value[k] for k in (
                "total_return_pct", "max_drawdown_pct", "closed_trades",
                "win_rate_pct", "profit_factor"
            )}
            for key, value in results.items()
        },
        "rule_based_hypotheses": {
            key: {metric: value[metric] for metric in (
                "total_return_pct", "max_drawdown_pct", "closed_trades",
                "win_rate_pct", "profit_factor"
            )}
            for key, value in hypothesis_comparison["hypotheses"].items()
        },
        "ml_walk_forward": {
            key: value["aggregate"]
            for key, value in ml_walk_forward["models"].items()
        },
        "profitability_gate": report["profitability_gate"],
        "output": str(out),
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
