import unittest
from datetime import datetime, timezone
from trading_intelligence.data import Candle
from trading_intelligence.timeframes import inspect_candle_gaps, resample_candles


class TimeframeTests(unittest.TestCase):
    def make(self, stamps):
        return [Candle(datetime.fromtimestamp(s, timezone.utc).isoformat(),
                       100+i, 102+i, 99+i, 101+i, 2)
                for i, s in enumerate(stamps)]

    def test_gap_report_counts_missing_bars(self):
        data = self.make([0, 300, 900])
        report = inspect_candle_gaps(data, "5m")
        self.assertEqual(report["gap_count"], 1)
        self.assertEqual(report["missing_bar_count"], 1)

    def test_resample_5m_to_15m_aggregates_ohlcv(self):
        data = self.make([0, 300, 600])
        result = resample_candles(data, "5m", "15m")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].open, 100)
        self.assertEqual(result[0].high, 104)
        self.assertEqual(result[0].low, 99)
        self.assertEqual(result[0].close, 103)
        self.assertEqual(result[0].volume, 6)

    def test_incomplete_bucket_is_discarded(self):
        data = self.make([0, 300])
        with self.assertRaises(ValueError):
            resample_candles(data, "5m", "15m")

    def test_rejects_non_multiple_timeframes(self):
        with self.assertRaises(ValueError):
            resample_candles(self.make([0, 300, 600]), "5m", "17m")

    def test_rejects_unordered_data(self):
        data = self.make([300, 0])
        with self.assertRaises(ValueError):
            inspect_candle_gaps(data, "5m")


if __name__ == "__main__":
    unittest.main()
