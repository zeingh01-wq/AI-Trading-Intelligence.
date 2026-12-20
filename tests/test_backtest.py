import unittest
from trading_intelligence.data import Candle
from trading_intelligence.backtest import run_backtest

class BacktestTests(unittest.TestCase):
    def test_requires_ordered_periods(self):
        with self.assertRaises(ValueError): run_backtest([], 10, 5)
    def test_no_future_or_live_connection_required(self):
        candles = [Candle(f"2025-01-{i:02d}", p, p+1, p-1, p, 100) for i,p in enumerate([10,9,8,9,10,11,12,11,10,9,8,7,6,5,4,3,2,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15], start=1)]
        result = run_backtest(candles, fast_period=2, slow_period=4)
        self.assertEqual(len(result.equity_curve), len(candles))
        self.assertTrue(result.final_cash > 0)

if __name__ == "__main__": unittest.main()
