"""Generic long-only signal backtester.

Signals are generated from completed candles and are acted on at the next
candle's open. OHLC ambiguity is resolved conservatively: stop-loss wins if
both stop and target are touched in one candle.
"""
from .backtest import Trade, BacktestResult


def run_signal_backtest(candles, signals, initial_cash=10000.0, fee_rate=0.001,
                        slippage_rate=0.0005, risk_fraction=0.01,
                        stop_loss_pct=0.05, take_profit_pct=0.10):
    if not candles or len(candles) != len(signals):
        raise ValueError("Candles and signals must have the same non-zero length")
    if initial_cash <= 0 or not 0 <= fee_rate < 1 or not 0 <= slippage_rate < 1:
        raise ValueError("Invalid cash, fee, or slippage setting")
    if not 0 < risk_fraction <= 1 or not 0 < stop_loss_pct < 1 or take_profit_pct <= 0:
        raise ValueError("Invalid risk, stop-loss, or take-profit setting")
    if any(signal not in (-1, 0, 1) for signal in signals):
        raise ValueError("Signals must be -1, 0, or 1")

    cash = float(initial_cash)
    position = None
    trades, curve = [], []
    for i, candle in enumerate(candles):
        # Signal at i-1 is known only after that candle closes.
        prior_signal = signals[i-1] if i > 0 else 0
        exited_this_bar = False

        if position is not None:
            stop, target = position["stop"], position["target"]
            fill, reason = None, None
            if candle.open <= stop:
                fill, reason = candle.open * (1 - slippage_rate), "stop_gap"
            elif candle.open >= target:
                fill, reason = target * (1 - slippage_rate), "take_profit_gap"
            elif candle.low <= stop:
                fill, reason = stop * (1 - slippage_rate), "stop_loss"
            elif candle.high >= target:
                fill, reason = target * (1 - slippage_rate), "take_profit"
            elif prior_signal == -1:
                fill, reason = candle.open * (1 - slippage_rate), "signal_exit"

            if fill is not None:
                proceeds = position["qty"] * fill * (1 - fee_rate)
                pnl = proceeds - position["cost"]
                cash += proceeds
                trades.append(Trade(position["time"], candle.timestamp,
                                    position["entry"], fill, position["qty"], pnl,
                                    pnl / position["cost"] * 100, reason))
                position = None
                exited_this_bar = True

        if position is None and not exited_this_bar and prior_signal == 1:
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

    final_equity = cash + (position["qty"] * candles[-1].close if position else 0.0)
    curve[-1]["equity"] = final_equity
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
