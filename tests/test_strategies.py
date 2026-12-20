import unittest
from trading_intelligence.data import Candle
from trading_intelligence.strategies import (
    sma_crossover_signals, rsi_reversion_signals, breakout_signals,
)


class StrategySignalTests(unittest.TestCase):
    def candles(self, closes):
        return [Candle(f"2025-01-{i+1:02d}", p, p+1, p-1, p, 1)
                for i, p in enumerate(closes)]

    def test_sma_signal_is_on_completed_cross_bar(self):
        data = self.candles([10, 9, 8, 9, 11, 13, 12, 10, 8])
        signals = sma_crossover_signals(data, 2, 3)
        self.assertEqual(len(signals), len(data))
        self.assertIn(1, signals)
        self.assertIn(-1, signals)

    def test_rsi_signals_have_no_early_values(self):
        data = self.candles([10, 9, 8, 7, 8, 9, 10, 11, 10, 9, 8])
        signals = rsi_reversion_signals(data, period=3)
        self.assertEqual(len(signals), len(data))
        self.assertEqual(signals[:3], [0, 0, 0])

    def test_breakout_uses_prior_window_not_current_bar(self):
        data = self.candles([10, 10, 10, 10, 15])
        signals = breakout_signals(data, lookback=3)
        self.assertEqual(signals[3], 0)
        self.assertEqual(signals[4], 1)

    def test_invalid_parameters_are_rejected(self):
        with self.assertRaises(ValueError):
            sma_crossover_signals(self.candles([1, 2, 3]), 5, 2)
        with self.assertRaises(ValueError):
            breakout_signals(self.candles([1, 2, 3]), 0)


if __name__ == "__main__":
    unittest.main()
