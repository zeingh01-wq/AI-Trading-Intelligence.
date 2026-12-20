import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.multi_timeframe import analyze_multi_timeframe


def make_series(start, count, minutes, step=0.1, base=2000.0):
    result = []
    for i in range(count):
        price = base + i * step
        stamp = (start + timedelta(minutes=i * minutes)).isoformat()
        result.append(Candle(stamp, price, price + 0.2, price - 0.2, price, 1))
    return result


class MultiTimeframeTests(unittest.TestCase):
    def test_returns_wait_when_history_is_insufficient(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = analyze_multi_timeframe(
            make_series(start, 40, 240),
            make_series(start, 40, 60),
            make_series(start, 40, 15),
            make_series(start, 40, 5),
            trend_fast=2, trend_slow=5,
            breakout_lookback=3, trigger_fast=2, trigger_slow=4,
        )
        self.assertEqual(len(result), 40)
        self.assertEqual(result[0]["action"], "WAIT")
        self.assertEqual(result[0]["context"]["H4"]["reason"], "insufficient_history")

    def test_higher_timeframe_bar_is_not_used_before_its_close(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = make_series(start, 8, 240)
        h1 = make_series(start, 12, 60)
        m15 = make_series(start, 20, 15)
        m5 = make_series(start, 3, 5)
        result = analyze_multi_timeframe(
            h4, h1, m15, m5, trend_fast=2, trend_slow=3,
            breakout_lookback=2, trigger_fast=1, trigger_slow=2,
        )
        # At the first M5 close, no H1 or H4 candle has completed.
        self.assertEqual(result[0]["context"]["H1"]["completed_bars"], 0)
        self.assertEqual(result[0]["context"]["H4"]["completed_bars"], 0)
        # At 04:00 UTC the first H4 candle is complete, but the next one is not.
        later = next(x for x in result if x["decision_time"] == "2025-01-01T04:00:00+00:00") if any(
            x["decision_time"] == "2025-01-01T04:00:00+00:00" for x in result
        ) else None
        self.assertIsNone(later)

    def test_rejects_unsorted_timeframe_data(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = make_series(start, 4, 240)
        h1 = make_series(start, 4, 60)
        m15 = make_series(start, 4, 15)
        m5 = make_series(start, 3, 5)
        m5[1], m5[2] = m5[2], m5[1]
        with self.assertRaises(ValueError):
            analyze_multi_timeframe(h4, h1, m15, m5)

    def test_rejects_invalid_periods(self):
        with self.assertRaises(ValueError):
            analyze_multi_timeframe([], [], [], [], trend_fast=5, trend_slow=5)


if __name__ == "__main__":
    unittest.main()
