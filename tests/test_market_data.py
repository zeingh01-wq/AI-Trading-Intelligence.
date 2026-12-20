import tempfile
import unittest
from pathlib import Path
from trading_intelligence.market_data import load_xauusd_csv


class XauusdCsvTests(unittest.TestCase):
    def load_text(self, content, timeframe="5m"):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False)
        try:
            handle.write(content)
            handle.close()
            return load_xauusd_csv(handle.name, timeframe)
        finally:
            Path(handle.name).unlink(missing_ok=True)

    def test_accepts_explicit_timezone_and_reports_clean_series(self):
        data = ("timestamp,open,high,low,close,volume,symbol\n"
                "2025-01-01T00:00:00Z,10,11,9,10,5,XAUUSD\n"
                "2025-01-01T00:05:00Z,10,12,9,11,6,XAUUSD\n"
                "2025-01-01T00:10:00Z,11,13,10,12,7,XAUUSD\n")
        result = self.load_text(data)
        self.assertEqual(result["symbol"], "XAUUSD")
        self.assertEqual(result["quality"]["rows"], 3)
        self.assertEqual(result["quality"]["gap_count"], 0)

    def test_accepts_datetime_alias_used_by_public_dataset(self):
        data = ("datetime,open,high,low,close,volume\n"
                "2025-01-01T00:00:00+00:00,10,11,9,10,5\n"
                "2025-01-01T00:05:00+00:00,10,12,9,11,6\n"
                "2025-01-01T00:10:00+00:00,11,13,10,12,7\n")
        result = self.load_text(data)
        self.assertEqual(result["quality"]["rows"], 3)

    def test_rejects_timezone_naive_timestamps(self):
        data = ("timestamp,open,high,low,close\n"
                "2025-01-01T00:00:00,10,11,9,10\n"
                "2025-01-01T00:05:00,10,12,9,11\n"
                "2025-01-01T00:10:00,11,13,10,12\n")
        with self.assertRaises(ValueError):
            self.load_text(data)

    def test_rejects_wrong_symbol(self):
        data = ("timestamp,open,high,low,close,symbol\n"
                "2025-01-01T00:00:00Z,10,11,9,10,EURUSD\n"
                "2025-01-01T00:05:00Z,10,12,9,11,EURUSD\n"
                "2025-01-01T00:10:00Z,11,13,10,12,EURUSD\n")
        with self.assertRaises(ValueError):
            self.load_text(data)

    def test_accepts_case_insensitive_symbol_header(self):
        data = ("timestamp,open,high,low,close,Symbol\n"
                "2025-01-01T00:00:00Z,10,11,9,10,XAUUSD\n"
                "2025-01-01T00:05:00Z,10,12,9,11,XAUUSD\n"
                "2025-01-01T00:10:00Z,11,13,10,12,XAUUSD\n")
        self.assertEqual(self.load_text(data)["symbol"], "XAUUSD")

    def test_rejects_misaligned_timestamp(self):
        data = ("timestamp,open,high,low,close\n"
                "2025-01-01T00:01:00Z,10,11,9,10\n"
                "2025-01-01T00:06:00Z,10,12,9,11\n"
                "2025-01-01T00:11:00Z,11,13,10,12\n")
        with self.assertRaises(ValueError):
            self.load_text(data)


if __name__ == "__main__":
    unittest.main()
