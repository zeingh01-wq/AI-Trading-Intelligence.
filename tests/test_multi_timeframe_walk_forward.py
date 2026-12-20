import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.multi_timeframe_walk_forward import (
    evaluate_multi_timeframe_walk_forward,
)


def series(start, count, minutes, step=0.03):
    values = []
    for index in range(count):
        price = 2000 + index * step
        stamp = (start + timedelta(minutes=index * minutes)).isoformat()
        values.append(Candle(stamp, price, price + 0.1, price - 0.1, price, 1))
    return values


class MultiTimeframeWalkForwardTests(unittest.TestCase):
    def test_runs_ordered_frozen_parameter_test_folds(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = series(start, 12, 240)
        h1 = series(start, 48, 60)
        m15 = series(start, 192, 15)
        m5 = series(start, 576, 5)
        report = evaluate_multi_timeframe_walk_forward(
            h4, h1, m15, m5, warmup_size=200,
            test_size=60, step_size=60,
            strategy_parameters={
                "trend_fast": 2, "trend_slow": 3,
                "breakout_lookback": 2,
                "trigger_fast": 1, "trigger_slow": 2,
            },
            fee_rate=0, spread_bps=0, slippage_bps=0,
        )
        self.assertEqual(report["aggregate"]["fold_count"], 6)
        self.assertTrue(report["protocol"]["parameters_are_frozen_not_optimized"])
        self.assertTrue(report["protocol"]["each_fold_starts_flat"])
        for left, right in zip(report["folds"], report["folds"][1:]):
            self.assertLess(left["test_end"], right["test_start"])

    def test_rejects_insufficient_warmup_or_test_data(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = series(start, 3, 240)
        h1 = series(start, 8, 60)
        m15 = series(start, 32, 15)
        m5 = series(start, 96, 5)
        with self.assertRaises(ValueError):
            evaluate_multi_timeframe_walk_forward(
                h4, h1, m15, m5, warmup_size=80, test_size=30
            )


if __name__ == "__main__":
    unittest.main()
