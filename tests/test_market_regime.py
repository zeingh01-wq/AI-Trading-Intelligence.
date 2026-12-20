import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.market_regime import classify_market_regimes


def series(closes, start=None, width=0.2):
    start = start or datetime(2025, 1, 1, tzinfo=timezone.utc)
    result = []
    for i, close in enumerate(closes):
        stamp = (start + timedelta(minutes=5 * i)).isoformat()
        result.append(Candle(stamp, close, close + width, close - width, close, 1))
    return result


class MarketRegimeTests(unittest.TestCase):
    def test_unknown_until_lookbacks_are_complete(self):
        candles = series([2000 + i for i in range(30)])
        result = classify_market_regimes(candles, lookback=5, volatility_lookback=6)
        self.assertEqual(result[9]["regime"], "unknown")
        self.assertNotEqual(result[10]["regime"], "unknown")

    def test_identifies_directional_uptrend(self):
        candles = series([2000 + i for i in range(40)])
        result = classify_market_regimes(
            candles, lookback=5, volatility_lookback=6)
        self.assertEqual(result[-1]["regime"], "trend_up")
        self.assertEqual(result[-1]["direction"], 1)

    def test_identifies_directional_downtrend(self):
        candles = series([2040 - i for i in range(40)])
        result = classify_market_regimes(
            candles, lookback=5, volatility_lookback=6)
        self.assertEqual(result[-1]["regime"], "trend_down")
        self.assertEqual(result[-1]["direction"], -1)

    def test_future_candles_cannot_change_past_regime(self):
        candles = series([2000 + i * 0.2 for i in range(35)])
        baseline = classify_market_regimes(
            candles, lookback=5, volatility_lookback=6)
        candles[-1] = Candle(candles[-1].timestamp, 9000, 9500, 8000, 9200, 1)
        changed = classify_market_regimes(
            candles, lookback=5, volatility_lookback=6)
        self.assertEqual(changed[:-1], baseline[:-1])

    def test_rejects_invalid_thresholds(self):
        with self.assertRaises(ValueError):
            classify_market_regimes([], lookback=1)
        with self.assertRaises(ValueError):
            classify_market_regimes([], trend_efficiency=0.1,
                                    range_efficiency=0.2)


if __name__ == "__main__":
    unittest.main()
