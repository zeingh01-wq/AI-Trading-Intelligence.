import tempfile
import unittest
from pathlib import Path
from trading_intelligence.data import load_csv


class DataTests(unittest.TestCase):
    def _load(self, content):
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False)
        try:
            handle.write(content)
            handle.close()
            return load_csv(handle.name)
        finally:
            Path(handle.name).unlink(missing_ok=True)

    def test_timestamp_order_uses_utc_not_lexical_text(self):
        data = ("timestamp,open,high,low,close\n"
                "2025-01-01T02:00:00+02:00,10,11,9,10\n"
                "2024-12-31T23:59:59Z,10,11,9,10\n"
                "2025-01-01T02:00:00Z,10,11,9,10\n")
        with self.assertRaises(ValueError):
            self._load(data)

    def test_rejects_nan(self):
        data = ("timestamp,open,high,low,close\n"
                "2025-01-01,10,11,9,10\n"
                "2025-01-02,nan,11,9,10\n"
                "2025-01-03,10,11,9,10\n")
        with self.assertRaises(ValueError):
            self._load(data)


if __name__ == "__main__":
    unittest.main()
