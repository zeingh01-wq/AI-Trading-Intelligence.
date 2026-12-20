"""Long-only SMA crossover backtester with conservative intrabar exits."""
from dataclasses import asdict, dataclass
from .indicators import sma

@dataclass
class Trade:
    entry_time: str
    exit_time: str
    entry_price: float
    exit_price: float
    quantity: float
    pnl: float
    return_pct: float
    reason: str

@dataclass
class BacktestResult:
    initial_cash: float
    final_cash: float
    total_return_pct: float
    win_rate_pct: float
    profit_factor: float
    max_drawdown_pct: float
    trades: list
    equity_curve: list
    def trade_rows(self):
        return [asdict(t) for t in self.trades]

def run_backtest(candles, fast_period=10, slow_period=30, initial_cash=10000.0,
                 fee_rate=0.001, slippage_rate=0.0005, risk_fraction=0.01,
                 stop_loss_pct=0.05, take_profit_pct=0.10):
    if fast_period <= 0 or slow_period <= fast_period:
        raise ValueError("Require 0 < fast_period < slow_period")
    if initial_cash <= 0 or not 0 <= fee_rate < 1 or not 0 <= slippage_rate < 1:
        raise ValueError("Invalid cash, fee, or slippage setting")
    if not 0 < risk_fraction <= 1 or not 0 < stop_loss_pct < 1 or take_profit_pct <= 0:
        raise ValueError("Invalid risk, stop-loss, or take-profit setting")
    closes = [c.close for c in candles]
    fast, slow = sma(closes, fast_period), sma(closes, slow_period)
    cash, position = float(initial_cash), None
    trades, curve = [], []
    peak = float(initial_cash)
    max_dd = 0.0
    for i, candle in enumerate(candles):
        # Execute yesterday's close signal at today's open to avoid look-ahead.
        if i > 0 and position is None and fast[i-1] is not None and slow[i-1] is not None and fast[i-1] > slow[i-1] and (i < 2 or fast[i-2] is None or slow[i-2] is None or fast[i-2] <= slow[i-2]):
            entry = candle.open * (1 + slippage_rate)
            stop = entry * (1 - stop_loss_pct)
            risk_cash = cash * risk_fraction
            qty = min(risk_cash / (entry - stop), cash / (entry * (1 + fee_rate)))
            cost = qty * entry * (1 + fee_rate)
            if qty > 0 and cost <= cash:
                cash -= cost
                position = {"entry": entry, "qty": qty, "stop": stop, "target": entry * (1 + take_profit_pct), "time": candle.timestamp, "cost": cost}
        if position is not None:
            exit_price, reason = None, None
            # If both levels are touched in one candle, assume stop first (conservative).
            if candle.low <= position["stop"]:
                exit_price, reason = position["stop"] * (1 - slippage_rate), "stop_loss"
            elif candle.high >= position["target"]:
                exit_price, reason = position["target"] * (1 - slippage_rate), "take_profit"
            elif i > 0 and fast[i-1] is not None and slow[i-1] is not None and fast[i-1] < slow[i-1]:
                exit_price, reason = candle.open * (1 - slippage_rate), "sma_exit"
            if exit_price is not None:
                proceeds = position["qty"] * exit_price * (1 - fee_rate)
                pnl = proceeds - position["cost"]
                cash += proceeds
                trades.append(Trade(position["time"], candle.timestamp, position["entry"], exit_price, position["qty"], pnl, pnl / position["cost"] * 100, reason))
                position = None
        equity = cash + (position["qty"] * candle.close if position else 0.0)
        curve.append({"timestamp": candle.timestamp, "equity": equity})
        peak = max(peak, equity)
        if peak:
            max_dd = max(max_dd, (peak - equity) / peak * 100)
    # Mark open positions to market; do not silently force-close them.
    final_equity = cash + (position["qty"] * candles[-1].close if position else 0.0)
    if curve:
        curve[-1]["equity"] = final_equity
    wins = [t.pnl for t in trades if t.pnl > 0]
    losses = [-t.pnl for t in trades if t.pnl < 0]
    gross_win, gross_loss = sum(wins), sum(losses)
    pf = gross_win / gross_loss if gross_loss else (float("inf") if gross_win else 0.0)
    return BacktestResult(float(initial_cash), final_equity, (final_equity / initial_cash - 1) * 100,
                          len(wins) / len(trades) * 100 if trades else 0.0, pf, max_dd, trades, curve)
