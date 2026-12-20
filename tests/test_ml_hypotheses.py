import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.ml_hypotheses import (
    ML_HYPOTHESES, evaluate_ml_hypotheses_walk_forward,
)


def market_series(count=600):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    result = []
    price = 2000.0
    for i in range(count):
        change = 0.08 if (i // 30) % 2 == 0 else -0.06
        change += ((i % 7) - 3) * 0.025
        opened = price
        close = max(1.0, opened + change)
        high = max(opened, close) + 0.15
        low = min(opened, close) - 0.15
        stamp = (start + timedelta(minutes=5*i)).isoformat()
        result.append(Candle(stamp, opened, high, low, close, 100 + (i % 9)*15))
        price = close
    return result


class MlHypothesisTests(unittest.TestCase):
    def test_three_ml_candidates_train_and_evaluate_fold_locally(self):
        candles = market_series()
        report = evaluate_ml_hypotheses_walk_forward(
            candles, warmup_size=300, test_size=100, step_size=100,
            fee_rate=0, spread_bps=0, slippage_bps=0,
        )
        self.assertEqual(set(report["models"]), set(ML_HYPOTHESES))
        self.assertTrue(report["protocol"]["training_and_scaling_use_training_rows_only"])
        for model in report["models"].values():
            self.assertEqual(model["aggregate"]["fold_count"], 3)

    def test_rejects_insufficient_data(self):
        with self.assertRaises(ValueError):
            evaluate_ml_hypotheses_walk_forward(market_series(100), warmup_size=80, test_size=30)


if __name__ == "__main__":
    unittest.main()
