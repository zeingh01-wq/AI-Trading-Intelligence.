import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.cost_sensitivity import run_cost_sensitivity


class CostSensitivityTests(unittest.TestCase):
    def fixture(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        prices = [(100, 101, 99, 100), (100, 102, 99, 101),
                  (101, 103, 100, 102), (102, 103, 101, 102)]
        candles, decisions = [], []
        for i, (o, h, l, c) in enumerate(prices):
            stamp = start + timedelta(minutes=5 * i)
            candles.append(Candle(stamp.isoformat(), o, h, l, c, 1))
            decisions.append({
                "decision_time": (stamp + timedelta(minutes=5)).isoformat(),
                "action": "BUY" if i == 0 else "WAIT",
            })
        return candles, decisions

    def test_costs_do_not_change_frozen_trade_count(self):
        candles, decisions = self.fixture()
        report = run_cost_sensitivity(
            candles, decisions, fee_rate=0.001, spread_bps=3,
            slippage_bps=2, stop_loss_pct=.10, take_profit_pct=.50,
        )
        counts = {row["trade_count"] for row in report["scenarios"]}
        self.assertEqual(len(counts), 1)
        self.assertEqual(report["base_case"]["cost_multiplier"], 1.0)

    def test_higher_costs_do_not_improve_same_trade_pnl(self):
        candles, decisions = self.fixture()
        report = run_cost_sensitivity(
            candles, decisions, fee_rate=0.001, spread_bps=3,
            slippage_bps=2, stop_loss_pct=.10, take_profit_pct=.50,
        )
        rows = {row["cost_multiplier"]: row for row in report["scenarios"]}
        self.assertGreaterEqual(
            rows[0.0]["final_equity"], rows[1.0]["final_equity"]
        )
        self.assertGreaterEqual(
            rows[1.0]["final_equity"], rows[2.0]["final_equity"]
        )

    def test_rejects_invalid_multipliers(self):
        candles, decisions = self.fixture()
        with self.assertRaises(ValueError):
            run_cost_sensitivity(candles, decisions, stress_multipliers=())
        with self.assertRaises(ValueError):
            run_cost_sensitivity(candles, decisions, stress_multipliers=(1, -1))
        with self.assertRaises(ValueError):
            run_cost_sensitivity(candles, decisions, stress_multipliers=(1, 1))


if __name__ == "__main__":
    unittest.main()
