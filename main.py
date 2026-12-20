"""Command-line interface for offline AI Trading Intelligence."""
import argparse
import csv
import json
from pathlib import Path

from trading_intelligence.backtest import run_backtest
from trading_intelligence.data import load_csv
from trading_intelligence.market_data import load_xauusd_csv
from trading_intelligence.metrics import evaluate_performance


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

    inspect = sub.add_parser(
        "inspect-xauusd", help="validate a user-supplied XAUUSD OHLCV CSV"
    )
    inspect.add_argument("--csv", required=True)
    inspect.add_argument("--timeframe", required=True, choices=["5m", "15m", "1h", "4h", "1d"])
    inspect.add_argument("--output", default="xauusd_data_quality.json")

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
    elif args.command == "inspect-xauusd":
        dataset = load_xauusd_csv(args.csv, args.timeframe)
        report = {key: value for key, value in dataset.items() if key != "candles"}
        Path(args.output).write_text(
            json.dumps(report, indent=2, allow_nan=False), encoding="utf-8"
        )
        print(json.dumps(report, indent=2, allow_nan=False))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
