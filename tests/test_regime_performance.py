import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from trading_intelligence.data import Candle
from trading_intelligence.regime_performance import summarize_regime_performance


def candles(count):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return [
        Candle((start + timedelta(minutes=5 * i)).isoformat(),
               2000 + i, 2000 + i + 0.2, 2000 + i - 0.2,
               2000 + i, 1)
        for i in range(count)
    ]


class RegimePerformanceTests(unittest.TestCase):
    def test_trade_is_attributed_to_entry_candle_regime(self):
        data = candles(80)
        trades = [
            SimpleNamespace(entry_time=data[-1].timestamp, pnl=10.0),
            SimpleNamespace(entry_time=data[-2].timestamp, pnl=-5.0),
        ]
        result = summarize_regime_performance(data, trades, initial_equity=1000)
        trend = result["regimes"]["trend_up"]
        self.assertEqual(trend["trades"], 2)
        self.assertEqual(trend["net_pnl"], 5.0)
        self.assertEqual(trend["return_pct_of_reference_equity"], 0.5)

    def test_small_sample_is_explicitly_inconclusive(self):
        data = candles(80)
        result = summarize_regime_performance(
            data, [SimpleNamespace(entry_time=data[-1].timestamp, pnl=2.0)])
        self.assertEqual(result["regimes"]["trend_up"]["sample_status"],
                         "insufficient_sample")

    def test_unmatched_trade_is_not_silently_assigned(self):
        data = candles(80)
        result = summarize_regime_performance(
            data, [SimpleNamespace(entry_time="missing", pnl=2.0)])
        self.assertEqual(result["unmatched_trades"], 1)


if __name__ == "__main__":
    unittest.main()
