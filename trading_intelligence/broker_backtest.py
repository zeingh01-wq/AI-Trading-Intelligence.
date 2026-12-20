"""Broker-spec-aware XAUUSD multi-timeframe backtest.

Requires explicit broker contract/tick/lot specifications. Tick value must be
quoted in the account currency per tick per lot. No broker defaults are used.
This is still a simplified OHLC research simulator, not an order-routing model.
"""
from datetime import timedelta
import math

from .backtest import BacktestResult, Trade
from .position_sizing import ContractSpec, size_xauusd_position
from .timeframes import _utc


def run_broker_spec_backtest(
    candles, decisions, *, contract_spec, initial_equity=10000.0,
    risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    spread_bps=2.0, slippage_bps=1.0,
    commission_per_lot_per_side=0.0,
):
    """Run a frozen M5 decision stream using broker tick value and lot rules."""
    if not isinstance(contract_spec, ContractSpec):
        raise TypeError("An explicit ContractSpec from the selected broker is required")
    contract_spec.validate()
    if not candles or len(candles) != len(decisions):
        raise ValueError("M5 candles and decisions must have the same non-zero length")
    values = (initial_equity, risk_fraction, stop_loss_pct, take_profit_pct,
              spread_bps, slippage_bps, commission_per_lot_per_side)
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("All broker backtest parameters must be finite")
    if initial_equity <= 0 or not 0 < risk_fraction <= 1:
        raise ValueError("Initial equity must be positive and risk_fraction in (0, 1]")
    if not 0 < stop_loss_pct < 1 or not 0 < take_profit_pct < 1:
        raise ValueError("Stop and target percentages must be in (0, 1)")
    if min(spread_bps, slippage_bps, commission_per_lot_per_side) < 0:
        raise ValueError("Execution costs cannot be negative")

    previous = None
    for candle, decision in zip(candles, decisions):
        opened = _utc(candle.timestamp)
        if previous is not None and opened <= previous:
            raise ValueError("M5 candles must be strictly chronological")
        previous = opened
        if decision.get("action") not in ("BUY", "SELL", "EXIT", "WAIT"):
            raise ValueError("Decision action must be BUY, SELL, EXIT, or WAIT")
        if _utc(decision["decision_time"]) != opened + timedelta(minutes=5):
            raise ValueError("Decision timestamp must equal its M5 candle close")

    cash = float(initial_equity)
    position = None
    trades, curve = [], []
    half_spread_rate = spread_bps / 20000.0
    slippage_rate = slippage_bps / 10000.0

    def fill_price(mid, direction):
        return mid * (1 + direction * (half_spread_rate + slippage_rate))

    def pnl_account_ccy(direction, entry, exit_, lots):
        ticks = (exit_ - entry) / contract_spec.tick_size
        return direction * ticks * contract_spec.tick_value_per_lot * lots

    def close_position(exit_mid, candle, reason):
        nonlocal cash, position
        direction = position["direction"]
        exit_fill = fill_price(exit_mid, -direction)
        gross = pnl_account_ccy(direction, position["entry"], exit_fill, position["lots"])
        exit_commission = position["lots"] * commission_per_lot_per_side
        net = gross - position["entry_commission"] - exit_commission
        cash += gross - exit_commission
        trades.append(Trade(
            position["time"], candle.timestamp, position["entry"],
            exit_fill, position["lots"], net,
            net / position["risk_budget"] * 100, reason,
        ))
        position = None

    for i, candle in enumerate(candles):
        action = decisions[i - 1]["action"] if i else "WAIT"
        exited = False

        if position is not None:
            direction = position["direction"]
            stop, target = position["stop"], position["target"]
            exit_mid, reason = None, None
            if direction == 1:
                if candle.open <= stop:
                    exit_mid, reason = candle.open, "stop_gap"
                elif candle.open >= target:
                    exit_mid, reason = target, "take_profit_gap"
                elif candle.low <= stop:
                    exit_mid, reason = stop, "stop_loss"
                elif candle.high >= target:
                    exit_mid, reason = target, "take_profit"
                elif action in ("SELL", "EXIT"):
                    exit_mid, reason = candle.open, "opposite_signal"
            else:
                if candle.open >= stop:
                    exit_mid, reason = candle.open, "stop_gap"
                elif candle.open <= target:
                    exit_mid, reason = target, "take_profit_gap"
                elif candle.high >= stop:
                    exit_mid, reason = stop, "stop_loss"
                elif candle.low <= target:
                    exit_mid, reason = target, "take_profit"
                elif action in ("BUY", "EXIT"):
                    exit_mid, reason = candle.open, "opposite_signal"
            if exit_mid is not None:
                close_position(exit_mid, candle, reason)
                exited = True

        if position is None and not exited and action in ("BUY", "SELL"):
            direction = 1 if action == "BUY" else -1
            entry = fill_price(candle.open, direction)
            stop = entry * (1 - stop_loss_pct) if direction == 1 else entry * (1 + stop_loss_pct)
            target = entry * (1 + take_profit_pct) if direction == 1 else entry * (1 - take_profit_pct)
            sizing = size_xauusd_position(
                equity=cash, risk_fraction=risk_fraction,
                entry_price=entry, stop_price=stop, spec=contract_spec,
                spread_price=candle.open * spread_bps / 10000.0,
                slippage_price=candle.open * slippage_bps / 10000.0,
                commission_per_lot_per_side=commission_per_lot_per_side,
            )
            if sizing.accepted:
                entry_commission = sizing.lots * commission_per_lot_per_side
                if entry_commission < cash:
                    cash -= entry_commission
                    position = {
                        "direction": direction, "entry": entry,
                        "lots": sizing.lots, "stop": stop, "target": target,
                        "time": candle.timestamp, "entry_commission": entry_commission,
                        "risk_budget": sizing.risk_budget,
                    }
                    if direction == 1:
                        if candle.low <= stop:
                            close_position(stop, candle, "entry_bar_stop")
                        elif candle.high >= target:
                            close_position(target, candle, "entry_bar_target")
                    else:
                        if candle.high >= stop:
                            close_position(stop, candle, "entry_bar_stop")
                        elif candle.low <= target:
                            close_position(target, candle, "entry_bar_target")

        equity = cash
        if position is not None:
            liquidation = fill_price(candle.close, -position["direction"])
            equity += pnl_account_ccy(
                position["direction"], position["entry"], liquidation, position["lots"]
            ) - position["lots"] * commission_per_lot_per_side
        curve.append({"timestamp": candle.timestamp, "equity": equity})

    if position is not None:
        close_position(candles[-1].close, candles[-1], "end_of_data")
        curve[-1] = {"timestamp": candles[-1].timestamp, "equity": cash}

    peak, max_drawdown = float(initial_equity), 0.0
    for point in curve:
        peak = max(peak, point["equity"])
        if peak > 0:
            max_drawdown = max(max_drawdown, (peak - point["equity"]) / peak * 100)
    wins = [t.pnl for t in trades if t.pnl > 0]
    losses = [-t.pnl for t in trades if t.pnl < 0]
    gross_profit, gross_loss = sum(wins), sum(losses)
    profit_factor = gross_profit / gross_loss if gross_loss else (None if gross_profit else 0.0)
    return BacktestResult(
        float(initial_equity), cash, (cash / initial_equity - 1) * 100,
        len(wins) / len(trades) * 100 if trades else 0.0,
        profit_factor, max_drawdown, trades, curve,
    )
