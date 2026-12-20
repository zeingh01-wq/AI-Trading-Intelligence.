"""Command-line interface for offline AI Trading Intelligence."""
import argparse
import csv
import json
from pathlib import Path

from trading_intelligence.backtest import run_backtest
from trading_intelligence.data import load_csv
from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.metrics import evaluate_performance
from trading_intelligence.multi_timeframe import analyze_multi_timeframe
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest
from trading_intelligence.position_sizing import ContractSpec
from trading_intelligence.broker_backtest import run_broker_spec_backtest
from trading_intelligence.regime_performance import summarize_regime_performance
from trading_intelligence.walk_forward import evaluate_walk_forward


def main():
    parser = argparse.ArgumentParser(
        description="Offline CSV research and backtesting; no live trading."
    )
    sub = parser.add_subparsers(dest="command")

    bt = sub.add_parser("backtest", help="run an SMA crossover backtest")
    bt.add_argument("--csv", required=True)
    bt.add_argument("--output", default="results")
    bt.add_argument("--fast", type=int, default=10)
    bt.add_argument("--slow", type=int, default=30)
    bt.add_argument("--cash", type=float, default=10000)
    bt.add_argument("--fee", type=float, default=0.001)
    bt.add_argument("--slippage", type=float, default=0.0005)
    bt.add_argument("--risk", type=float, default=0.01)
    bt.add_argument("--stop", type=float, default=0.05)
    bt.add_argument("--target", type=float, default=0.10)

    wf = sub.add_parser(
        "walk-forward", help="run frozen chronological strategy and regime diagnostics"
    )
    wf.add_argument("--csv", required=True, help="ordered OHLCV CSV")
    wf.add_argument("--train-size", type=int, required=True, help="warm-up/training window in candles")
    wf.add_argument("--test-size", type=int, required=True, help="out-of-sample test window in candles")
    wf.add_argument("--step-size", type=int, help="fold step; defaults to test-size")
    wf.add_argument("--strategies", help="comma-separated registry names; defaults to all registered strategies")
    wf.add_argument("--output", default="walk_forward_summary.json")
    wf.add_argument("--cash", type=float, default=10000.0)
    wf.add_argument("--fee", type=float, default=0.001)
    wf.add_argument("--slippage", type=float, default=0.0005)
    wf.add_argument("--risk", type=float, default=0.01)
    wf.add_argument("--stop", type=float, default=0.05)
    wf.add_argument("--target", type=float, default=0.10)
    wf.add_argument("--regime-min-sample", type=int, default=30,
                    help="minimum trades before regime sample is labeled descriptive_only")

    inspect = sub.add_parser(
        "inspect-xauusd", help="validate a user-supplied XAUUSD OHLCV CSV"
    )
    inspect.add_argument("--csv", required=True)
    inspect.add_argument("--timeframe", required=True, choices=["5m", "15m", "1h", "4h", "1d"])
    inspect.add_argument("--output", default="xauusd_data_quality.json")

    mtf = sub.add_parser(
        "analyze-xauusd", help="run causal H4/H1/M15/M5 research alignment"
    )
    mtf.add_argument("--h4", required=True, help="H4 XAUUSD CSV")
    mtf.add_argument("--h1", required=True, help="H1 XAUUSD CSV")
    mtf.add_argument("--m15", required=True, help="M15 XAUUSD CSV")
    mtf.add_argument("--m5", required=True, help="M5 XAUUSD CSV")
    mtf.add_argument("--output", default="results_mtf")
    mtf.add_argument("--cash", type=float, default=10000.0)
    mtf.add_argument("--fee", type=float, default=0.0005)
    mtf.add_argument("--spread-bps", type=float, default=2.0)
    mtf.add_argument("--slippage-bps", type=float, default=1.0)
    mtf.add_argument("--risk", type=float, default=0.01)
    mtf.add_argument("--stop", type=float, default=0.005)
    mtf.add_argument("--target", type=float, default=0.01)
    mtf.add_argument("--trend-fast", type=int, default=10)
    mtf.add_argument("--trend-slow", type=int, default=30)
    mtf.add_argument("--breakout-lookback", type=int, default=20)
    mtf.add_argument("--trigger-fast", type=int, default=5)
    mtf.add_argument("--trigger-slow", type=int, default=13)

    broker = sub.add_parser(
        "analyze-xauusd-broker",
        help="run XAUUSD research using explicit broker contract/tick/lot specifications",
    )
    broker.add_argument("--h4", required=True)
    broker.add_argument("--h1", required=True)
    broker.add_argument("--m15", required=True)
    broker.add_argument("--m5", required=True)
    broker.add_argument("--contract-spec-json", required=True,
                        help="JSON file with exact broker ContractSpec fields")
    broker.add_argument("--output", default="results_xauusd_broker")
    broker.add_argument("--cash", type=float, default=10000.0)
    broker.add_argument("--risk", type=float, default=0.01)
    broker.add_argument("--stop", type=float, default=0.005)
    broker.add_argument("--target", type=float, default=0.01)
    broker.add_argument("--spread-bps", type=float, required=True,
                        help="explicit full-spread sensitivity assumption; not a live/historical Exness spread")
    broker.add_argument("--slippage-bps", type=float, required=True,
                        help="explicit per-side slippage stress assumption")
    broker.add_argument("--commission-per-lot-per-side", type=float, default=0.0,
                        help="Exness Standard published commission is zero; override only if your account terms differ")
    broker.add_argument("--trend-fast", type=int, default=10)
    broker.add_argument("--trend-slow", type=int, default=30)
    broker.add_argument("--breakout-lookback", type=int, default=20)
    broker.add_argument("--trigger-fast", type=int, default=5)
    broker.add_argument("--trigger-slow", type=int, default=13)

    args = parser.parse_args()
    if args.command == "backtest":
        candles = load_csv(args.csv)
        result = run_backtest(
            candles, args.fast, args.slow, args.cash, args.fee,
            args.slippage, args.risk, args.stop, args.target
        )
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        rows = result.trade_rows()
        with (out / "trades.csv").open("w", newline="", encoding="utf-8") as handle:
            fields = list(rows[0]) if rows else [
                "entry_time", "exit_time", "entry_price", "exit_price",
                "quantity", "pnl", "return_pct", "reason"
            ]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with (out / "equity_curve.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "equity"])
            writer.writeheader()
            writer.writerows(result.equity_curve)
        summary = {
            "initial_cash": result.initial_cash,
            "final_equity": result.final_cash,
            "total_return_pct": result.total_return_pct,
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
            "max_drawdown_pct": result.max_drawdown_pct,
            "closed_trades": len(result.trades),
            "performance_diagnostics": evaluate_performance(result, candles),
        }
        (out / "summary.json").write_text(
            json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8"
        )
        print(json.dumps(summary, indent=2, allow_nan=False))
    elif args.command == "walk-forward":
        candles = load_csv(args.csv)
        strategy_names = (
            [name.strip() for name in args.strategies.split(",") if name.strip()]
            if args.strategies else None
        )
        report = evaluate_walk_forward(
            candles, train_size=args.train_size, test_size=args.test_size,
            step_size=args.step_size, strategy_names=strategy_names,
            initial_cash=args.cash, fee_rate=args.fee,
            slippage_rate=args.slippage, risk_fraction=args.risk,
            stop_loss_pct=args.stop, take_profit_pct=args.target,
            regime_min_sample_warning=args.regime_min_sample,
        )
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
        )
        print(json.dumps({
            "output_file": str(output),
            "strategies": {
                name: strategy["aggregate"]
                for name, strategy in report["strategies"].items()
            },
            "fold_count": len(next(iter(report["strategies"].values()))["folds"]),
            "regime_attribution": "included per fold; causal and diagnostic only",
            "warning": report["protocol"]["warning"],
        }, indent=2, allow_nan=False))
    elif args.command == "inspect-xauusd":
        dataset = load_xauusd_csv(args.csv, args.timeframe)
        report = {key: value for key, value in dataset.items() if key != "candles"}
        Path(args.output).write_text(
            json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
        )
        print(json.dumps(report, indent=2, allow_nan=False))
    elif args.command == "analyze-xauusd":
        h4 = load_xauusd_csv(args.h4, "4h")["candles"]
        h1 = load_xauusd_csv(args.h1, "1h")["candles"]
        m15 = load_xauusd_csv(args.m15, "15m")["candles"]
        m5 = load_xauusd_csv(args.m5, "5m")["candles"]
        decisions = analyze_multi_timeframe(
            h4, h1, m15, m5,
            trend_fast=args.trend_fast,
            trend_slow=args.trend_slow,
            breakout_lookback=args.breakout_lookback,
            trigger_fast=args.trigger_fast,
            trigger_slow=args.trigger_slow,
        )
        result = run_multi_timeframe_backtest(
            m5, decisions, initial_cash=args.cash, fee_rate=args.fee,
            spread_bps=args.spread_bps, slippage_bps=args.slippage_bps,
            risk_fraction=args.risk, stop_loss_pct=args.stop,
            take_profit_pct=args.target,
        )
        # M5 annualization assumes 23 trading hours per day and 252 days;
        # users must replace this with the actual broker session calendar.
        diagnostics = evaluate_performance(result, m5, periods_per_year=252 * 23 * 12)
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        report = {
            "instrument": "XAUUSD",
            "method": "H4/H1 trend + M15 breakout + M5 fresh crossover",
            "decision_count": len(decisions),
            "decision_counts": {
                action: sum(item["action"] == action for item in decisions)
                for action in ("BUY", "SELL", "WAIT")
            },
            "initial_cash": result.initial_cash,
            "final_equity": result.final_equity,
            "total_return_pct": result.total_return_pct,
            "max_drawdown_pct": result.max_drawdown_pct,
            "closed_trades": len(result.trades),
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
            "performance_diagnostics": diagnostics,
            "per_regime_trade_attribution": summarize_regime_performance(
                m5, result.trades, initial_equity=args.cash
            ),
            "assumptions": {
                "fee_rate_per_side": args.fee,
                "spread_bps": args.spread_bps,
                "slippage_bps_per_side": args.slippage_bps,
                "risk_fraction": args.risk,
                "stop_loss_pct": args.stop,
                "take_profit_pct": args.target,
                "sharpe_annualization": "252 days x 23 hours x 12 M5 bars; approximate only",
            },
            "warning": (
                "Research-only historical simulation. No real market data is bundled. "
                "The simulator omits broker contract sizing, swap, leverage, margin, "
                "variable spreads, and market impact. No profitability claim is made."
            ),
        }
        (out / "summary.json").write_text(
            json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
        )
        (out / "decisions.json").write_text(
            json.dumps(decisions, indent=2, allow_nan=False), encoding="utf-8"
        )
        with (out / "trades.csv").open("w", newline="", encoding="utf-8") as handle:
            rows = result.trade_rows()
            fields = list(rows[0]) if rows else [
                "entry_time", "exit_time", "entry_price", "exit_price",
                "quantity", "pnl", "return_pct", "reason"
            ]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with (out / "equity_curve.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "equity"])
            writer.writeheader()
            writer.writerows(result.equity_curve)
        print(json.dumps({
            "instrument": report["instrument"],
            "decision_counts": report["decision_counts"],
            "initial_cash": report["initial_cash"],
            "final_equity": report["final_equity"],
            "total_return_pct": report["total_return_pct"],
            "max_drawdown_pct": report["max_drawdown_pct"],
            "closed_trades": report["closed_trades"],
            "output_directory": str(out),
            "warning": report["warning"],
        }, indent=2, allow_nan=False))
    elif args.command == "analyze-xauusd-broker":
        raw_spec = json.loads(Path(args.contract_spec_json).read_text(encoding="utf-8"))
        required_spec_fields = {
            "contract_size", "tick_size", "tick_value_per_lot",
            "lot_step", "min_lot", "max_lot",
        }
        if set(raw_spec) != required_spec_fields:
            raise ValueError(
                "Contract spec JSON must contain exactly: "
                + ", ".join(sorted(required_spec_fields))
            )
        contract_spec = ContractSpec(**raw_spec)
        contract_spec.validate()
        h4 = load_xauusd_csv(args.h4, "4h")["candles"]
        h1 = load_xauusd_csv(args.h1, "1h")["candles"]
        m15 = load_xauusd_csv(args.m15, "15m")["candles"]
        m5 = load_xauusd_csv(args.m5, "5m")["candles"]
        decisions = analyze_multi_timeframe(
            h4, h1, m15, m5,
            trend_fast=args.trend_fast,
            trend_slow=args.trend_slow,
            breakout_lookback=args.breakout_lookback,
            trigger_fast=args.trigger_fast,
            trigger_slow=args.trigger_slow,
        )
        result = run_broker_spec_backtest(
            m5, decisions, contract_spec=contract_spec,
            initial_equity=args.cash, risk_fraction=args.risk,
            stop_loss_pct=args.stop, take_profit_pct=args.target,
            spread_bps=args.spread_bps, slippage_bps=args.slippage_bps,
            commission_per_lot_per_side=args.commission_per_lot_per_side,
        )
        diagnostics = evaluate_performance(
            result, m5, periods_per_year=252 * 23 * 12
        )
        out = Path(args.output)
        out.mkdir(parents=True, exist_ok=True)
        rows = result.trade_rows()
        report = {
            "instrument": "XAUUSD",
            "execution_model": "explicit_broker_contract_tick_value_and_lots",
            "decision_counts": {
                action: sum(item["action"] == action for item in decisions)
                for action in ("BUY", "SELL", "WAIT")
            },
            "initial_equity": result.initial_equity,
            "final_equity": result.final_equity,
            "total_return_pct": result.total_return_pct,
            "max_drawdown_pct": result.max_drawdown_pct,
            "closed_trades": len(result.trades),
            "win_rate_pct": result.win_rate_pct,
            "profit_factor": result.profit_factor,
            "performance_diagnostics": diagnostics,
            "per_regime_trade_attribution": summarize_regime_performance(
                m5, result.trades, initial_equity=args.cash
            ),
            "contract_spec": raw_spec,
            "cost_assumptions": {
                "spread_bps_full": args.spread_bps,
                "slippage_bps_per_side": args.slippage_bps,
                "commission_per_lot_per_side": args.commission_per_lot_per_side,
            },
            "warning": (
                "Research-only. Verify contract and costs against the selected "
                "broker's official XAUUSD specification. Margin, leverage, swaps, "
                "variable spreads, and partial fills are not modeled. No live orders."
            ),
        }
        (out / "summary.json").write_text(
            json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
        )
        (out / "decisions.json").write_text(
            json.dumps(decisions, indent=2, allow_nan=False), encoding="utf-8"
        )
        with (out / "trades.csv").open("w", newline="", encoding="utf-8") as handle:
            fields = list(rows[0]) if rows else [
                "entry_time", "exit_time", "entry_price", "exit_price",
                "quantity", "pnl", "return_pct", "reason"
            ]
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        with (out / "equity_curve.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "equity"])
            writer.writeheader()
            writer.writerows(result.equity_curve)
        print(json.dumps({
            "instrument": report["instrument"],
            "execution_model": report["execution_model"],
            "decision_counts": report["decision_counts"],
            "initial_equity": report["initial_equity"],
            "final_equity": report["final_equity"],
            "total_return_pct": report["total_return_pct"],
            "max_drawdown_pct": report["max_drawdown_pct"],
            "closed_trades": report["closed_trades"],
            "output_directory": str(out),
            "warning": report["warning"],
        }, indent=2, allow_nan=False))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
