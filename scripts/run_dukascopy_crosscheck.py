"""Cross-check GetData's public XAUUSD sample against Dukascopy's public bid feed."""
import csv
import hashlib
import json
import math
from statistics import median
import sys
import urllib.request
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trading_intelligence.data import _parse_timestamp
from trading_intelligence.data_quality import (
    assess_feed_consistency, summarize_observed_time_gaps,
)
from trading_intelligence.hypothesis_comparison import compare_hypotheses
from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.metrics import evaluate_performance
from trading_intelligence.multi_timeframe import analyze_multi_timeframe
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest
from trading_intelligence.multi_timeframe_walk_forward import evaluate_multi_timeframe_walk_forward
from trading_intelligence.ml_hypotheses import evaluate_ml_hypotheses_walk_forward
from trading_intelligence.timeframes import inspect_candle_gaps, resample_candles


GETDATA_URL = (
    "https://raw.githubusercontent.com/getdata-finance/"
    "xauusd-5m-ohlcv-metals-historical-data/main/XAUUSD_5m.csv"
)
DUKASCOPY_TOOL = "dukascopy-node@1.52.0"


def correlation(left, right):
    if len(left) < 2:
        return None
    mean_left = sum(left) / len(left)
    mean_right = sum(right) / len(right)
    cov = sum((x-mean_left)*(y-mean_right) for x, y in zip(left, right))
    var_left = sum((x-mean_left)**2 for x in left)
    var_right = sum((y-mean_right)**2 for y in right)
    denom = math.sqrt(var_left * var_right)
    return cov / denom if denom else None


def main():
    out = ROOT / "research_output"
    out.mkdir(exist_ok=True)
    dukascopy_path = out / "dukascopy_xauusd_m5.csv"
    if not dukascopy_path.exists():
        raise FileNotFoundError(f"Expected Dukascopy export at {dukascopy_path}")

    request = urllib.request.Request(
        GETDATA_URL, headers={"User-Agent": "AI-Trading-Intelligence-crosscheck/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        getdata_bytes = response.read()
    getdata_path = out / "getdata_xauusd_m5.csv"
    getdata_path.write_bytes(getdata_bytes)
    getdata_sha256 = hashlib.sha256(getdata_bytes).hexdigest()

    getdata = load_xauusd_csv(getdata_path, "5m")["candles"]
    dukascopy = load_xauusd_csv(dukascopy_path, "5m")["candles"]

    get_map = {_parse_timestamp(c.timestamp): c for c in getdata}
    duk_map = {_parse_timestamp(c.timestamp): c for c in dukascopy}
    common = sorted(set(get_map).intersection(duk_map))
    if len(common) < 100:
        raise ValueError(f"Insufficient overlapping timestamps: {len(common)}")

    get_close = [get_map[t].close for t in common]
    duk_close = [duk_map[t].close for t in common]
    differences = [b-a for a, b in zip(get_close, duk_close)]
    abs_differences = sorted(abs(value) for value in differences)
    median_abs = abs_differences[len(abs_differences)//2]
    monthly_differences = {}
    for stamp, difference in zip(common, differences):
        month = stamp.strftime("%Y-%m")
        monthly_differences.setdefault(month, []).append(difference)
    monthly_summary = {
        month: {
            "bars": len(values),
            "mean_signed_difference": sum(values) / len(values),
            "median_signed_difference": sorted(values)[len(values)//2],
            "mean_absolute_difference": sum(abs(value) for value in values) / len(values),
        }
        for month, values in monthly_differences.items()
    }
    median_abs_difference_pct = median([
        abs(value) / price * 100
        for value, price in zip(differences, get_close)
        if price > 0
    ])
    feed_gate = assess_feed_consistency(median_abs_difference_pct, 0.1)
    price_comparison = {
        "common_timestamps": len(common),
        "median_absolute_close_difference_pct_of_getdata": median_abs_difference_pct,
        "feed_consistency_threshold_pct": feed_gate["threshold_pct"],
        "feed_consistency_status": feed_gate["status"],
        "may_merge_feeds": feed_gate["may_merge_feeds"],
        "getdata_bars": len(getdata),
        "dukascopy_bars": len(dukascopy),
        "getdata_coverage_pct": len(common) / len(getdata) * 100,
        "dukascopy_coverage_pct": len(common) / len(dukascopy) * 100,
        "first_common_timestamp": common[0].isoformat(),
        "last_common_timestamp": common[-1].isoformat(),
        "close_correlation": correlation(get_close, duk_close),
        "close_mean_absolute_difference": sum(abs_differences) / len(abs_differences),
        "close_median_absolute_difference": median_abs,
        "close_max_absolute_difference": max(abs_differences),
        "close_exact_match_pct": sum(value < 1e-8 for value in abs_differences) / len(abs_differences) * 100,
        "mean_signed_close_difference_dukascopy_minus_getdata": sum(differences) / len(differences),
        "median_signed_close_difference_dukascopy_minus_getdata": (
            sorted(differences)[len(differences)//2]
        ),
        "getdata_close_min_max": [min(get_close), max(get_close)],
        "dukascopy_close_min_max": [min(duk_close), max(duk_close)],
        "first_five_price_pairs": [
            {
                "timestamp": common[i].isoformat(),
                "getdata_close": get_close[i],
                "dukascopy_bid_close": duk_close[i],
                "difference": differences[i],
            }
            for i in range(min(5, len(common)))
        ],
        "last_five_price_pairs": [
            {
                "timestamp": common[i].isoformat(),
                "getdata_close": get_close[i],
                "dukascopy_bid_close": duk_close[i],
                "difference": differences[i],
            }
            for i in range(max(0, len(common)-5), len(common))
        ],
        "monthly_difference_summary": monthly_summary,
    }

    m15 = resample_candles(dukascopy, "5m", "15m")
    h1 = resample_candles(dukascopy, "5m", "1h")
    h4 = resample_candles(dukascopy, "5m", "4h")
    decisions = analyze_multi_timeframe(h4, h1, m15, dukascopy)
    mtf_result = run_multi_timeframe_backtest(
        dukascopy, decisions, initial_cash=10000.0,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    mtf_performance = evaluate_performance(
        mtf_result, dukascopy, periods_per_year=252*23*12
    )
    mtf_walk_forward = evaluate_multi_timeframe_walk_forward(
        h4, h1, m15, dukascopy, warmup_size=8000,
        test_size=5000, step_size=5000,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    rule_comparison = compare_hypotheses(
        dukascopy, fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )
    ml_walk_forward = evaluate_ml_hypotheses_walk_forward(
        dukascopy, warmup_size=8000, test_size=5000, step_size=5000,
        fee_rate=0.0005, spread_bps=2.0, slippage_bps=1.0,
        risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    )

    report = {
        "data_sources": {
            "getdata": {
                "url": GETDATA_URL,
                "repository": "https://github.com/getdata-finance/xauusd-5m-ohlcv-metals-historical-data",
                "declared_repository_license": "MIT",
                "sha256": getdata_sha256,
                "volume_type": "tick volume per source README",
            },
            "dukascopy": {
                "provider": "Dukascopy public historical feed",
                "retrieval_tool": DUKASCOPY_TOOL,
                "price_side": "bid",
                "timestamp_convention": "candle open",
                "timezone": "UTC",
                "volume_type": "tick volume",
                "tool_license": "MIT for downloader software; this is not a statement of data licensing",
            },
        },
        "cross_feed_price_comparison": price_comparison,
        "data_quality_gate": {
            **feed_gate,
            "policy": (
                "A mismatch blocks merging or cross-feed pooling. Each source may "
                "still be researched independently with its own costs and results."
            ),
        },
        "observed_time_gap_diagnostics": {
            "getdata_m5": summarize_observed_time_gaps(getdata, "5m"),
            "dukascopy_m5": summarize_observed_time_gaps(dukascopy, "5m"),
        },
        "dukascopy_data": {
            "m5_bars": len(dukascopy),
            "m15_bars_resampled": len(m15),
            "h1_bars_resampled": len(h1),
            "h4_bars_resampled": len(h4),
            "first_m5_timestamp": dukascopy[0].timestamp,
            "last_m5_timestamp": dukascopy[-1].timestamp,
            "m5_gap_report": {
                key: value for key, value in inspect_candle_gaps(dukascopy, "5m").items()
                if key != "gaps"
            },
        },
        "multi_timeframe_full_sample": {
            "decision_counts": {
                action: sum(item["action"] == action for item in decisions)
                for action in ("BUY", "SELL", "WAIT")
            },
            "final_equity": mtf_result.final_equity,
            "total_return_pct": mtf_result.total_return_pct,
            "max_drawdown_pct": mtf_result.max_drawdown_pct,
            "closed_trades": len(mtf_result.trades),
            "profit_factor": mtf_result.profit_factor,
            "diagnostics": mtf_performance,
        },
        "multi_timeframe_walk_forward": mtf_walk_forward,
        "rule_based_hypotheses_base_cost": rule_comparison,
        "machine_learning_walk_forward_base_cost": ml_walk_forward,
        "limitations": [
            "A second retrieval channel is not automatically an independent venue or broker feed.",
            "The public Dukascopy data is bid-side; spread and ask-side execution are approximated by fixed costs.",
            "The comparison is valid only on exact common UTC candle-open timestamps.",
            "OHLC/tick volume does not expose order-book depth or true exchange volume-at-price.",
            "The simulator omits broker contract size, tick value, leverage, margin, swaps, variable spread, and market impact.",
            "No model has demonstrated a reliable positive edge; do not use live.",
        ],
    }
    (out / "dukascopy_crosscheck_summary.json").write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "dukascopy_rule_hypotheses.json").write_text(
        json.dumps(rule_comparison, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "dukascopy_ml_walk_forward.json").write_text(
        json.dumps(ml_walk_forward, indent=2, allow_nan=False), encoding="utf-8"
    )
    (out / "dukascopy_mtf_walk_forward.json").write_text(
        json.dumps(mtf_walk_forward, indent=2, allow_nan=False), encoding="utf-8"
    )
    print(json.dumps({
        "cross_feed": price_comparison,
        "data_quality_gate": report["data_quality_gate"],
        "observed_time_gap_diagnostics": report["observed_time_gap_diagnostics"],
        "dukascopy_mtf": report["multi_timeframe_full_sample"],
        "mtf_walk_forward": mtf_walk_forward["aggregate"],
        "rule_based": {
            key: {metric: value[metric] for metric in (
                "total_return_pct", "max_drawdown_pct", "closed_trades", "profit_factor"
            )}
            for key, value in rule_comparison["hypotheses"].items()
        },
        "ml": {key: value["aggregate"] for key, value in ml_walk_forward["models"].items()},
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
