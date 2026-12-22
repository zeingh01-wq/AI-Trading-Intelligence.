import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.multi_timeframe_backtest import run_multi_timeframe_backtest


def fixture(prices):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    candles = []
    decisions = []
    for i, (open_price, high, low, close) in enumerate(prices):
        stamp = start + timedelta(minutes=5 * i)
        candles.append(Candle(stamp.isoformat(), open_price, high, low, close, 1))
        decisions.append({
            "decision_time": (stamp + timedelta(minutes=5)).isoformat(),
            "action": "WAIT",
        })
    return candles, decisions


class MultiTimeframeBacktestTests(unittest.TestCase):
    def test_buy_decision_executes_at_next_open(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (101, 103, 100, 102),
            (102, 103, 101, 102),
            (103, 104, 102, 103),
        ])
        decisions[0]["action"] = "BUY"
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.10, take_profit_pct=.50,
        )
        self.assertEqual(len(result.trades), 1)  # final position is liquidated
        self.assertEqual(result.trades[0].reason, "end_of_data")
        self.assertGreater(result.equity_curve[1]["equity"], 10000)
        self.assertGreater(result.equity_curve[1]["equity"], result.initial_cash)
        self.assertEqual(result.final_cash, result.equity_curve[-1]["equity"])

    def test_exit_action_closes_long_without_opening_short(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 102, 99, 101),
            (101, 102, 100, 101),
            (101, 102, 100, 101),
        ])
        decisions[0]["action"] = "BUY"
        decisions[1]["action"] = "EXIT"
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.10, take_profit_pct=.50,
        )
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].reason, "opposite_signal")
        self.assertEqual(result.trades[0].exit_price, 101)

    def test_short_stop_is_applied_on_adverse_move(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 101, 99, 100),
            (100, 112, 99, 110),
            (110, 111, 109, 110),
        ])
        decisions[0]["action"] = "SELL"
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.05, take_profit_pct=.10,
        )
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].reason, "stop_loss")
        self.assertLess(result.trades[0].pnl, 0)

    def test_entry_bar_stop_is_not_ignored(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 112, 94, 100),
            (100, 101, 99, 100),
        ])
        decisions[0]["action"] = "BUY"
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.05, take_profit_pct=.10,
        )
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].reason, "entry_bar_stop")
        self.assertLess(result.trades[0].pnl, 0)

    def test_open_short_is_liquidated_at_final_close(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 101, 99, 100),
            (100, 101, 99, 98),
        ])
        decisions[0]["action"] = "SELL"
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.10, take_profit_pct=.50,
        )
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].reason, "end_of_data")
        self.assertGreater(result.trades[0].pnl, 0)
        self.assertEqual(result.final_cash, result.equity_curve[-1]["equity"])

    def test_position_size_includes_round_trip_execution_costs(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 101, 99, 100),
            (100, 101, 99, 100),
        ])
        decisions[0]["action"] = "BUY"
        risk_fraction = 0.01
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0.001, spread_bps=20,
            slippage_bps=10, risk_fraction=risk_fraction,
            stop_loss_pct=0.05, take_profit_pct=0.50,
        )
        trade = result.trades[0]
        modeled_stop = trade.entry_price * (1 - 0.05)
        modeled_stop_fill = modeled_stop * (1 - (20 / 20000 + 10 / 10000))
        modeled_loss_per_unit = (
            trade.entry_price - modeled_stop_fill
            + 0.001 * (trade.entry_price + modeled_stop_fill)
        )
        estimated_risk = trade.quantity * modeled_loss_per_unit
        self.assertLessEqual(estimated_risk, 10000 * risk_fraction + 1e-8)

    def test_open_position_equity_includes_estimated_exit_costs(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 101, 99, 100),
            (100, 101, 99, 100),
        ])
        decisions[0]["action"] = "BUY"
        fee_rate, spread_bps, slippage_bps = 0.001, 20, 10
        result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=fee_rate,
            spread_bps=spread_bps, slippage_bps=slippage_bps,
            stop_loss_pct=0.10, take_profit_pct=0.50,
        )
        trade = result.trades[0]
        half_spread = spread_bps / 20000
        slippage = slippage_bps / 10000
        liquidation = candles[1].close * (1 - half_spread - slippage)
        entry_fee = trade.quantity * trade.entry_price * fee_rate
        expected_equity = (
            result.initial_cash - entry_fee
            + (liquidation - trade.entry_price) * trade.quantity
            - trade.quantity * liquidation * fee_rate
        )
        self.assertAlmostEqual(
            result.equity_curve[1]["equity"], expected_equity, places=8
        )

    def test_default_commission_is_zero_for_selected_standard_profile(self):
        candles, decisions = fixture([
            (100, 101, 99, 100),
            (100, 102, 99, 101),
            (101, 102, 100, 101),
        ])
        decisions[0]["action"] = "BUY"
        default_result = run_multi_timeframe_backtest(
            candles, decisions, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.10, take_profit_pct=.50,
        )
        zero_fee_result = run_multi_timeframe_backtest(
            candles, decisions, fee_rate=0, spread_bps=0, slippage_bps=0,
            stop_loss_pct=.10, take_profit_pct=.50,
        )
        self.assertAlmostEqual(default_result.final_cash, zero_fee_result.final_cash)

    def test_rejects_nonfinite_cost_and_invalid_short_target(self):
        candles, decisions = fixture([(100, 101, 99, 100)] * 3)
        with self.assertRaises(ValueError):
            run_multi_timeframe_backtest(candles, decisions, spread_bps=float("nan"))
        with self.assertRaises(ValueError):
            run_multi_timeframe_backtest(candles, decisions, take_profit_pct=1.0)

    def test_rejects_nonmatching_decision_time(self):
        candles, decisions = fixture([(100, 101, 99, 100)] * 3)
        decisions[1]["decision_time"] = "2025-01-01T00:06:00+00:00"
        with self.assertRaises(ValueError):
            run_multi_timeframe_backtest(candles, decisions)

    def test_rejects_missing_decisions(self):
        candles, decisions = fixture([(100, 101, 99, 100)] * 3)
        with self.assertRaises(ValueError):
            run_multi_timeframe_backtest(candles, decisions[:2])


if __name__ == "__main__":
    unittest.main()
