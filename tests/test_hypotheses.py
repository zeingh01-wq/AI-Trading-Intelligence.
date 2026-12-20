import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.hypotheses import (
    HYPOTHESIS_REGISTRY, generate_hypothesis_signals,
)


def sample(count=300):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    result = []
    price = 2000.0
    for i in range(count):
        change = ((i % 17) - 8) * 0.12
        opened = price
        close = max(1.0, opened + change)
        high = max(opened, close) + 0.25 + (i % 3) * 0.05
        low = min(opened, close) - 0.25 - (i % 4) * 0.04
        stamp = (start + timedelta(minutes=5*i)).isoformat()
        result.append(Candle(stamp, opened, high, low, close, 100 + (i % 11) * 25))
        price = close
    return result


class HypothesisTests(unittest.TestCase):
    def test_twelve_rule_hypotheses_are_registered(self):
        self.assertEqual(len(HYPOTHESIS_REGISTRY), 12)
        families = {item["family"] for item in HYPOTHESIS_REGISTRY.values()}
        self.assertEqual(families, {"wyckoff", "smc_ict", "volume_profile", "quantitative"})

    def test_every_hypothesis_returns_valid_causal_signal_vector(self):
        candles = sample()
        for name in HYPOTHESIS_REGISTRY:
            with self.subTest(hypothesis=name):
                signals = generate_hypothesis_signals(candles, name)
                self.assertEqual(len(signals), len(candles))
                self.assertTrue(all(value in (-1, 0, 1) for value in signals))

    def test_rejects_unknown_hypothesis(self):
        with self.assertRaises(ValueError):
            generate_hypothesis_signals(sample(10), "made_up")

    def test_invalid_windows_are_rejected(self):
        with self.assertRaises(ValueError):
            generate_hypothesis_signals(sample(50), "smc_liquidity_sweep", lookback=1)


if __name__ == "__main__":
    unittest.main()
