"""Long-history development-only screen of independent rule hypotheses.

The latest chronological 20% is reserved and is never passed to signal
generation or backtesting. This is a coarse screening pass, not OOS validation
or candidate approval. Parameters are fixed; no optimization is performed.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.hypothesis_comparison import compare_hypotheses
from trading_intelligence.hypotheses import HYPOTHESIS_REGISTRY
from trading_intelligence.strategy_candidates import CANDIDATE_REGISTRY, analyze_strategy_candidate
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest
from trading_intelligence.timeframes import resample_candles


SCENARIOS = {
    "base": {"fee_rate": 0.0, "spread_bps": 2.0, "slippage_bps": 1.0},
    "stress_1_5x": {"fee_rate": 0.0, "spread_bps": 3.0, "slippage_bps": 1.5},
    "stress_2x": {"fee_rate": 0.0, "spread_bps": 4.0, "slippage_bps": 2.0},
}


def compact_result(name, item):
    diagnostics = item.get("diagnostics", {})
    return {
        "family": item["family"],
        "label": item["label"],
        "signal_counts": item["signal_counts"],
        "closed_trades": item["closed_trades"],
        "total_return_pct": item["total_return_pct"],
        "max_drawdown_pct": item["max_drawdown_pct"],
        "win_rate_pct": item["win_rate_pct"],
        "profit_factor": item["profit_factor"],
        "expectancy_per_trade": diagnostics.get("expectancy_per_trade"),
        "average_win": diagnostics.get("average_win"),
        "average_loss": diagnostics.get("average_loss"),
    }


def main():
    output = ROOT / "research_output"
    source = output / "dukascopy_xauusd_m5_long.csv"
    if not source.is_file():
        raise FileNotFoundError(source)

    loaded = load_xauusd_csv(source, "5m")
    all_m5 = loaded["candles"]
    split_index = int(len(all_m5) * 0.80)
    development = all_m5[:split_index]
    reserved = all_m5[split_index:]
    if not development or not reserved:
        raise ValueError("Insufficient data for development/holdout split")

    names = list(HYPOTHESIS_REGISTRY)
    results = {}
    for scenario_name, costs in SCENARIOS.items():
        compared = compare_hypotheses(
            development,
            hypothesis_names=names,
            initial_cash=10000.0,
            fee_rate=costs["fee_rate"],
            spread_bps=costs["spread_bps"],
            slippage_bps=costs["slippage_bps"],
            risk_fraction=0.01,
            stop_loss_pct=0.005,
            take_profit_pct=0.01,
        )
        results[scenario_name] = {
            "cost_assumptions": costs,
            "hypotheses": {
                name: compact_result(name, item)
                for name, item in compared["hypotheses"].items()
            },
        }


    # Three newly registered MTF hypotheses. Development-only chronological
    # folds; the reserved final 20% is not resampled or passed to these rules.
    m15 = resample_candles(development, "5m", "15m")
    h1 = resample_candles(development, "5m", "1h")
    h4 = resample_candles(development, "5m", "4h")
    warmup, test_size = 100000, 40000
    mtf_candidates = {}
    for candidate in CANDIDATE_REGISTRY:
        decisions = analyze_strategy_candidate(h4, h1, m15, development, candidate)
        candidate_scenarios = {}
        for scenario_name, costs in SCENARIOS.items():
            fold_rows = []
            for fold_number, start in enumerate(
                range(warmup, len(development) - test_size + 1, test_size), 1
            ):
                end = start + test_size
                result = run_multi_timeframe_backtest(
                    development[start:end], decisions[start:end],
                    initial_cash=10000.0, fee_rate=costs["fee_rate"],
                    spread_bps=costs["spread_bps"],
                    slippage_bps=costs["slippage_bps"],
                    risk_fraction=0.01, stop_loss_pct=0.005,
                    take_profit_pct=0.01,
                )
                wins = sum(t.pnl for t in result.trades if t.pnl > 0)
                losses = -sum(t.pnl for t in result.trades if t.pnl < 0)
                fold_rows.append({
                    "fold": fold_number,
                    "test_start": development[start].timestamp,
                    "test_end": development[end-1].timestamp,
                    "return_pct": result.total_return_pct,
                    "max_drawdown_pct": result.max_drawdown_pct,
                    "closed_trades": len(result.trades),
                    "net_pnl": sum(t.pnl for t in result.trades),
                    "expectancy_per_trade": (
                        sum(t.pnl for t in result.trades) / len(result.trades)
                        if result.trades else None
                    ),
                    "profit_factor": wins / losses if losses else (None if wins else 0.0),
                })
            total_trades = sum(row["closed_trades"] for row in fold_rows)
            total_pnl = sum(row["net_pnl"] for row in fold_rows)
            total_wins = sum(
                t.pnl for start in range(warmup, len(development) - test_size + 1, test_size)
                for t in run_multi_timeframe_backtest(
                    development[start:start+test_size], decisions[start:start+test_size],
                    initial_cash=10000.0, fee_rate=costs["fee_rate"],
                    spread_bps=costs["spread_bps"], slippage_bps=costs["slippage_bps"],
                    risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
                ).trades if t.pnl > 0
            )
            total_losses = -sum(
                t.pnl for start in range(warmup, len(development) - test_size + 1, test_size)
                for t in run_multi_timeframe_backtest(
                    development[start:start+test_size], decisions[start:start+test_size],
                    initial_cash=10000.0, fee_rate=costs["fee_rate"],
                    spread_bps=costs["spread_bps"], slippage_bps=costs["slippage_bps"],
                    risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
                ).trades if t.pnl < 0
            )
            returns = [row["return_pct"] for row in fold_rows]
            candidate_scenarios[scenario_name] = {
                "folds": fold_rows,
                "fold_count": len(fold_rows),
                "positive_folds": sum(value > 0 for value in returns),
                "mean_fold_return_pct": sum(returns) / len(returns) if returns else 0.0,
                "median_fold_return_pct": sorted(returns)[len(returns)//2] if returns else 0.0,
                "closed_trades": total_trades,
                "net_pnl": total_pnl,
                "expectancy_per_trade": total_pnl / total_trades if total_trades else None,
                "profit_factor": total_wins / total_losses if total_losses else (None if total_wins else 0.0),
            }
        mtf_candidates[candidate] = {
            "family": CANDIDATE_REGISTRY[candidate]["family"],
            "hypothesis": CANDIDATE_REGISTRY[candidate]["hypothesis"],
            "parameters": CANDIDATE_REGISTRY[candidate]["parameters"],
            "walk_forward_by_cost_scenario": candidate_scenarios,
        }

    report = {
        "instrument": "XAUUSD",
        "source": {
            "provider": "Dukascopy public historical feed",
            "price_side": "bid",
            "timeframe": "M5",
            "timezone": "UTC",
            "timestamp_convention": "candle open",
            "source_license": "Not inferred from downloader license; verify provider terms.",
            "broker_cost_profile": "Exness Standard published commission: zero; this is not a complete broker execution simulation.",
        },
        "data": {
            "total_m5_bars": len(all_m5),
            "development_m5_bars": len(development),
            "development_start": development[0].timestamp,
            "development_end": development[-1].timestamp,
            "reserved_holdout_m5_bars": len(reserved),
            "reserved_holdout_start": reserved[0].timestamp,
            "reserved_holdout_end": reserved[-1].timestamp,
            "reserved_holdout_status": "RESERVED_NOT_EVALUATED",
        },
        "protocol": {
            "candidate_count": len(names),
        "new_mtf_candidate_count": len(mtf_candidates),
            "candidate_names": names,
            "independent_runs": True,
            "same_risk_and_execution_model": True,
            "signals_execute_next_m5_open": True,
            "parameter_search": False,
            "scope": "Development-only full-period screening; not chronological OOS validation.",
            "holdout_access": False,
            "candidate_selection": False,
            "warning": (
                "Exness Standard commission is modeled as zero based on published account terms; spread and slippage remain explicit fixed research scenarios, not historical broker quotes. Do not rank or select a winner from this screen. It is a coarse "
                "development diagnostic with simplified fixed costs, not proof "
                "of an edge. Run chronological walk-forward on any redesigned "
                "candidate, freeze it, then evaluate the untouched holdout once."
            ),
        },
        "cost_scenarios": results,
        "new_mtf_candidate_walk_forward": mtf_candidates,
        "decision": {
            "status": "SCREEN_ONLY",
            "candidate_approved": False,
            "paper_or_live_trading_authorized": False,
        },
        "limitations": [
            "Dukascopy bid data is not the user's Exness execution history.",
            "Fixed spread and slippage do not reproduce historical variable bid/ask costs.",
            "Swap, financing, margin, market impact, and account-currency conversion are not fully modeled.",
            "Tick volume is not centralized exchange volume; volume-based candidates are proxies.",
            "Full-development-period results are not out-of-sample results.",
            "The final chronological 20% is reserved and was not inspected by this script.",
        ],
    }
    destination = output / "long_history_hypothesis_screen.json"
    destination.write_text(
        json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
    )
    print(json.dumps({
        "data": report["data"],
        "candidate_count": len(names),
        "scenarios": {
            scenario: {
                name: {
                    "return_pct": metrics["total_return_pct"],
                    "trades": metrics["closed_trades"],
                    "profit_factor": metrics["profit_factor"],
                    "drawdown_pct": metrics["max_drawdown_pct"],
                }
                for name, metrics in payload["hypotheses"].items()
            }
            for scenario, payload in results.items()
        },
        "decision": report["decision"],
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
