"""Long-only SMA crossover backtester with explicit, conservative execution rules."""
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
    final_equity: float
    total_return_pct: float
    win_rate_pct: float
    profit_factor: float | None
    max_drawdown_pct: float
    trades: list
    equity_curve: list

    @property
    def final_cash(self):
        """Backward-compatible alias; this value is marked-to-market equity."""
        return self.final_equity

    def trade_rows(self):
        return [asdict(t) for t in self.trades]


def run_backtest(candles, fast_period=10, slow_period=30, initial_cash=10000.0,
                 fee_rate=0.001, slippage_rate=0.0005, risk_fraction=0.01,
                 stop_loss_pct=0.05, take_profit_pct=0.10):
    if not candles:
        raise ValueError("At least one candle is required")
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
    peak, max_dd = float(initial_cash), 0.0

    for i, candle in enumerate(candles):
        # Signals use the previous completed candle; orders execute at this candle's open.
        cross_up = (i > 1 and fast[i-1] is not None and slow[i-1] is not None
                    and fast[i-2] is not None and slow[i-2] is not None
                    and fast[i-1] > slow[i-1] and fast[i-2] <= slow[i-2])
        cross_down = (i > 1 and fast[i-1] is not None and slow[i-1] is not None
                      and fast[i-2] is not None and slow[i-2] is not None
                      and fast[i-1] < slow[i-1] and fast[i-2] >= slow[i-2])

        if position is not None:
            stop, target = position["stop"], position["target"]
            exit_price, reason = None, None
            # Gaps through a stop fill at the worse opening price, not at the stale stop.
            if candle.open <= stop:
                exit_price, reason = candle.open * (1 - slippage_rate), "stop_gap"
            elif candle.open >= target:
                # Conservative target fill: do not assume price improvement on a gap.
                exit_price, reason = target * (1 - slippage_rate), "take_profit_gap"
            else:
                # Intrabar path is unknowable from OHLC. If both levels trade, stop wins.
                hit_stop, hit_target = candle.low <= stop, candle.high >= target
                if hit_stop:
                    exit_price, reason = stop * (1 - slippage_rate), "stop_loss"
                elif hit_target:
                    exit_price, reason = target * (1 - slippage_rate), "take_profit"
                elif cross_down:
                    exit_price, reason = candle.open * (1 - slippage_rate), "sma_exit"

            if exit_price is not None:
                proceeds = position["qty"] * exit_price * (1 - fee_rate)
                pnl = proceeds - position["cost"]
                cash += proceeds
                trades.append(Trade(position["time"], candle.timestamp, position["entry"],
                                    exit_price, position["qty"], pnl,
                                    pnl / position["cost"] * 100, reason))
                position = None

        # Do not re-enter on the same candle that closed a position.
        if position is None and cross_up and (not trades or trades[-1].exit_time != candle.timestamp):
            entry = candle.open * (1 + slippage_rate)
            stop = entry * (1 - stop_loss_pct)
            risk_cash = cash * risk_fraction
            qty = min(risk_cash / (entry - stop), cash / (entry * (1 + fee_rate)))
            cost = qty * entry * (1 + fee_rate)
            if qty > 0 and cost <= cash:
                cash -= cost
                position = {"entry": entry, "qty": qty, "stop": stop,
                            "target": entry * (1 + take_profit_pct),
                            "time": candle.timestamp, "cost": cost}

        equity = cash + (position["qty"] * candle.close if position else 0.0)
        curve.append({"timestamp": candle.timestamp, "equity": equity})
        peak = max(peak, equity)
        max_dd = max(max_dd, (peak - equity) / peak * 100 if peak else 0.0)

    # Open positions remain marked-to-market; they are not silently liquidated.
    final_equity = cash + (position["qty"] * candles[-1].close if position else 0.0)
    if curve:
        curve[-1]["equity"] = final_equity
    # Recompute drawdown from the final reported curve, including its last point.
    peak, max_dd = float(initial_cash), 0.0
    for point in curve:
        peak = max(peak, point["equity"])
        if peak:
            max_dd = max(max_dd, (peak - point["equity"]) / peak * 100)

    wins = [t.pnl for t in trades if t.pnl > 0]
    losses = [-t.pnl for t in trades if t.pnl < 0]
    gross_win, gross_loss = sum(wins), sum(losses)
    pf = gross_win / gross_loss if gross_loss else (None if gross_win else 0.0)
    return BacktestResult(float(initial_cash), final_equity,
                          (final_equity / initial_cash - 1) * 100,
                          len(wins) / len(trades) * 100 if trades else 0.0,
                          pf, max_dd, trades, curve)
