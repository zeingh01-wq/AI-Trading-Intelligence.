"""Cost-aware long/short simulator for multi-timeframe research decisions.

Decisions are made at M5 close and executed no earlier than the next M5 open.
OHLC ambiguity is resolved against the position (stop first). No leverage,
swap, broker contract sizing, or live orders are modeled.
"""
from datetime import timedelta
import math

from .backtest import BacktestResult, Trade
from .timeframes import _utc


def run_multi_timeframe_backtest(candles, decisions, initial_cash=10000.0,
                                 fee_rate=0.0, spread_bps=2.0,
                                 slippage_bps=1.0, risk_fraction=0.01,
                                 stop_loss_pct=0.005,
                                 take_profit_pct=0.01):
    if not candles or len(candles) != len(decisions):
        raise ValueError("M5 candles and decisions must have the same non-zero length")
    numeric = (initial_cash, fee_rate, spread_bps, slippage_bps,
               risk_fraction, stop_loss_pct, take_profit_pct)
    if not all(math.isfinite(float(value)) for value in numeric):
        raise ValueError("All simulator parameters must be finite numbers")
    if initial_cash <= 0 or not 0 <= fee_rate < 1:
        raise ValueError("Invalid initial cash or fee rate")
    if spread_bps < 0 or slippage_bps < 0:
        raise ValueError("Spread and slippage cannot be negative")
    if spread_bps / 20000.0 + slippage_bps / 10000.0 >= 1:
        raise ValueError("Combined spread and slippage must be below 100%")
    if not 0 < risk_fraction <= 1 or not 0 < stop_loss_pct < 1 or not 0 < take_profit_pct < 1:
        raise ValueError("Risk, stop-loss, and take-profit percentages must be between 0 and 1")

    previous = None
    for candle, decision in zip(candles, decisions):
        opened = _utc(candle.timestamp)
        if previous is not None and opened <= previous:
            raise ValueError("M5 candles must be strictly chronological")
        previous = opened
        if decision.get("action") not in ("BUY", "SELL", "EXIT", "WAIT"):
            raise ValueError("Decision action must be BUY, SELL, EXIT, or WAIT")
        expected_close = opened + timedelta(minutes=5)
        if _utc(decision["decision_time"]) != expected_close:
            raise ValueError("Decision timestamp must equal its M5 candle close")

    cash = float(initial_cash)
    position = None
    trades, curve = [], []
    half_spread = spread_bps / 20000.0
    slippage = slippage_bps / 10000.0

    for index, candle in enumerate(candles):
        # Decision i-1 is known only after its candle closes.
        prior_action = decisions[index - 1]["action"] if index > 0 else "WAIT"
        exited = False

        if position is not None:
            direction = position["direction"]
            stop, target = position["stop"], position["target"]
            exit_price, reason = None, None

            if direction == 1:
                if candle.open <= stop:
                    exit_price, reason = candle.open * (1 - half_spread - slippage), "stop_gap"
                elif candle.open >= target:
                    exit_price, reason = target * (1 - half_spread - slippage), "take_profit_gap"
                elif candle.low <= stop:
                    exit_price, reason = stop * (1 - half_spread - slippage), "stop_loss"
                elif candle.high >= target:
                    exit_price, reason = target * (1 - half_spread - slippage), "take_profit"
                elif prior_action in ("SELL", "EXIT"):
                    exit_price, reason = candle.open * (1 - half_spread - slippage), "opposite_signal"
            else:
                if candle.open >= stop:
                    exit_price, reason = candle.open * (1 + half_spread + slippage), "stop_gap"
                elif candle.open <= target:
                    exit_price, reason = target * (1 + half_spread + slippage), "take_profit_gap"
                elif candle.high >= stop:
                    exit_price, reason = stop * (1 + half_spread + slippage), "stop_loss"
                elif candle.low <= target:
                    exit_price, reason = target * (1 + half_spread + slippage), "take_profit"
                elif prior_action in ("BUY", "EXIT"):
                    exit_price, reason = candle.open * (1 + half_spread + slippage), "opposite_signal"

            if exit_price is not None:
                exit_fee = position["qty"] * exit_price * fee_rate
                gross_pnl = direction * (exit_price - position["entry"]) * position["qty"]
                net_pnl = gross_pnl - position["entry_fee"] - exit_fee
                cash += gross_pnl - exit_fee
                entry_cost = position["entry"] * position["qty"] + position["entry_fee"]
                trades.append(Trade(
                    position["time"], candle.timestamp, position["entry"],
                    exit_price, position["qty"], net_pnl,
                    net_pnl / entry_cost * 100, reason
                ))
                position = None
                exited = True

        if position is None and not exited and prior_action in ("BUY", "SELL"):
            direction = 1 if prior_action == "BUY" else -1
            entry = candle.open * (1 + direction * (half_spread + slippage))
            risk_cash = cash * risk_fraction
            # Size against the modeled stop fill, including round-trip spread,
            # slippage, and percentage fees, rather than stop distance alone.
            planned_stop = entry * (1 - direction * stop_loss_pct)
            modeled_stop_fill = planned_stop * (1 - direction * (half_spread + slippage))
            stop_loss_per_unit = (
                direction * (entry - modeled_stop_fill)
                + fee_rate * (entry + modeled_stop_fill)
            )
            if stop_loss_per_unit <= 0:
                raise ValueError("Modeled stop risk per unit must be positive")
            qty_by_risk = risk_cash / stop_loss_per_unit
            qty_by_cash = cash / (entry * (1 + fee_rate))
            qty = min(qty_by_risk, qty_by_cash)
            entry_fee = qty * entry * fee_rate
            if qty > 0 and entry_fee < cash:
                cash -= entry_fee
                if direction == 1:
                    stop = entry * (1 - stop_loss_pct)
                    target = entry * (1 + take_profit_pct)
                else:
                    stop = entry * (1 + stop_loss_pct)
                    target = entry * (1 - take_profit_pct)
                position = {
                    "direction": direction, "entry": entry, "qty": qty,
                    "stop": stop, "target": target, "time": candle.timestamp,
                    "entry_fee": entry_fee,
                }
                # Position is live immediately after the next-bar open.
                # Resolve same-bar stop/target ambiguity conservatively.
                same_bar_exit, same_bar_reason = None, None
                if direction == 1:
                    if candle.low <= stop:
                        same_bar_exit, same_bar_reason = stop * (1 - half_spread - slippage), "entry_bar_stop"
                    elif candle.high >= target:
                        same_bar_exit, same_bar_reason = target * (1 - half_spread - slippage), "entry_bar_target"
                else:
                    if candle.high >= stop:
                        same_bar_exit, same_bar_reason = stop * (1 + half_spread + slippage), "entry_bar_stop"
                    elif candle.low <= target:
                        same_bar_exit, same_bar_reason = target * (1 + half_spread + slippage), "entry_bar_target"
                if same_bar_exit is not None:
                    exit_fee = position["qty"] * same_bar_exit * fee_rate
                    gross_pnl = direction * (same_bar_exit - position["entry"]) * position["qty"]
                    net_pnl = gross_pnl - position["entry_fee"] - exit_fee
                    cash += gross_pnl - exit_fee
                    entry_cost = position["entry"] * position["qty"] + position["entry_fee"]
                    trades.append(Trade(
                        position["time"], candle.timestamp, position["entry"],
                        same_bar_exit, position["qty"], net_pnl,
                        net_pnl / entry_cost * 100, same_bar_reason
                    ))
                    position = None

        equity = cash
        if position is not None:
            # Mark open positions at an estimated immediate liquidation fill,
            # including the exit-side spread, slippage, and percentage fee.
            direction = position["direction"]
            liquidation_price = candle.close * (
                1 - direction * (half_spread + slippage)
            )
            liquidation_fee = position["qty"] * liquidation_price * fee_rate
            equity += (
                direction * (liquidation_price - position["entry"])
                * position["qty"] - liquidation_fee
            )
        curve.append({"timestamp": candle.timestamp, "equity": equity})

    # Realize any remaining position at the final available close.
    # This keeps final equity and trade statistics on the same realized basis.
    if position is not None:
        direction = position["direction"]
        last_close = candles[-1].close
        exit_price = last_close * (1 - direction * (half_spread + slippage))
        exit_fee = position["qty"] * exit_price * fee_rate
        gross_pnl = direction * (exit_price - position["entry"]) * position["qty"]
        net_pnl = gross_pnl - position["entry_fee"] - exit_fee
        cash += gross_pnl - exit_fee
        entry_cost = position["entry"] * position["qty"] + position["entry_fee"]
        trades.append(Trade(
            position["time"], candles[-1].timestamp, position["entry"],
            exit_price, position["qty"], net_pnl,
            net_pnl / entry_cost * 100, "end_of_data"
        ))
        position = None
        curve[-1] = {"timestamp": candles[-1].timestamp, "equity": cash}

    final_equity = cash
    peak, max_drawdown = float(initial_cash), 0.0
    for point in curve:
        peak = max(peak, point["equity"])
        if peak > 0:
            max_drawdown = max(
                max_drawdown, (peak - point["equity"]) / peak * 100
            )

    wins = [trade.pnl for trade in trades if trade.pnl > 0]
    losses = [-trade.pnl for trade in trades if trade.pnl < 0]
    gross_profit, gross_loss = sum(wins), sum(losses)
    profit_factor = (
        gross_profit / gross_loss if gross_loss
        else (None if gross_profit else 0.0)
    )
    return BacktestResult(
        float(initial_cash), final_equity,
        (final_equity / initial_cash - 1) * 100,
        len(wins) / len(trades) * 100 if trades else 0.0,
        profit_factor, max_drawdown, trades, curve
    )
