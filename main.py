"""Command-line interface for AI Trading Intelligence."""
import argparse, csv, json
from pathlib import Path
from trading_intelligence.data import load_csv
from trading_intelligence.backtest import run_backtest
from trading_intelligence.metrics import evaluate_performance

def main():
    parser = argparse.ArgumentParser(description="Offline CSV backtesting tool; no live trading.")
    sub = parser.add_subparsers(dest="command")
    bt = sub.add_parser("backtest", help="run an SMA crossover backtest")
    bt.add_argument("--csv", required=True, help="OHLCV CSV path")
    bt.add_argument("--output", default="results")
    bt.add_argument("--fast", type=int, default=10)
    bt.add_argument("--slow", type=int, default=30)
    bt.add_argument("--cash", type=float, default=10000)
    bt.add_argument("--fee", type=float, default=0.001, help="fee rate, e.g. 0.001 = 0.1%")
    bt.add_argument("--slippage", type=float, default=0.0005)
    bt.add_argument("--risk", type=float, default=0.01)
    bt.add_argument("--stop", type=float, default=0.05)
    bt.add_argument("--target", type=float, default=0.10)
    args = parser.parse_args()
    if args.command != "backtest":
        parser.print_help(); return
    candles = load_csv(args.csv)
    result = run_backtest(candles, args.fast, args.slow, args.cash, args.fee, args.slippage, args.risk, args.stop, args.target)
    out = Path(args.output); out.mkdir(parents=True, exist_ok=True)
    with (out / "trades.csv").open("w", newline="", encoding="utf-8") as f:
        rows = result.trade_rows(); writer = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["entry_time","exit_time","entry_price","exit_price","quantity","pnl","return_pct","reason"]); writer.writeheader(); writer.writerows(rows)
    with (out / "equity_curve.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp","equity"]); writer.writeheader(); writer.writerows(result.equity_curve)
    summary = {"initial_cash":result.initial_cash,"final_equity":result.final_cash,"total_return_pct":result.total_return_pct,"win_rate_pct":result.win_rate_pct,"profit_factor":result.profit_factor,"max_drawdown_pct":result.max_drawdown_pct,"closed_trades":len(result.trades),"performance_diagnostics":evaluate_performance(result, candles)}
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))

if __name__ == "__main__": main()
