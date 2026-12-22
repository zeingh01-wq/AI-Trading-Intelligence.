import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.strategy_candidates import (
    CANDIDATE_REGISTRY, analyze_strategy_candidate,
)
from trading_intelligence.timeframes import resample_candles


def make_m5(count):
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    candles = []
    price = 2000.0
    for i in range(count):
        # Deterministic oscillating path with valid OHLC.
        delta = 0.15 if (i // 18) % 2 == 0 else -0.12
        opened = price
        close = opened + delta
        high = max(opened, close) + 0.08
        low = min(opened, close) - 0.08
        candles.append(Candle((start + timedelta(minutes=5*i)).isoformat(),
                              opened, high, low, close, 100 + (i % 7)))
        price = close
    return candles


class StrategyCandidateTests(unittest.TestCase):
    def test_registry_has_three_independent_candidates(self):
        self.assertEqual(len(CANDIDATE_REGISTRY), 3)
        self.assertEqual(len(set(CANDIDATE_REGISTRY)), 3)

    def test_all_candidates_emit_one_valid_decision_per_m5_bar(self):
        m5 = make_m5(3000)
        m15 = resample_candles(m5, "5m", "15m")
        h1 = resample_candles(m5, "5m", "1h")
        h4 = resample_candles(m5, "5m", "4h")
        for name in CANDIDATE_REGISTRY:
            decisions = analyze_strategy_candidate(h4, h1, m15, m5, name)
            self.assertEqual(len(decisions), len(m5))
            self.assertTrue(all(d["action"] in ("BUY", "SELL", "WAIT")
                                for d in decisions))
            self.assertTrue(all(d["decision_time"] for d in decisions))

    def test_prefix_invariance_prevents_future_data_from_changing_past(self):
        m5 = make_m5(4000)
        prefix = m5[:3000]
        full_sets = (
            resample_candles(m5, "5m", "4h"),
            resample_candles(m5, "5m", "1h"),
            resample_candles(m5, "5m", "15m"),
        )
        prefix_sets = (
            resample_candles(prefix, "5m", "4h"),
            resample_candles(prefix, "5m", "1h"),
            resample_candles(prefix, "5m", "15m"),
        )
        for name in CANDIDATE_REGISTRY:
            full = analyze_strategy_candidate(*full_sets, m5, name)
            partial = analyze_strategy_candidate(*prefix_sets, prefix, name)
            self.assertEqual(
                [d["action"] for d in full[:len(prefix)]],
                [d["action"] for d in partial],
            )


if __name__ == "__main__":
    unittest.main()
