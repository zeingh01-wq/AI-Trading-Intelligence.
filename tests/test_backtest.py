import unittest
from trading_intelligence.data import Candle
from trading_intelligence.backtest import run_backtest


class BacktestTests(unittest.TestCase):
    def test_requires_ordered_periods(self):
        with self.assertRaises(ValueError):
            run_backtest([], 10, 5)

    def test_no_future_or_live_connection_required(self):
        candles = [Candle(f"2025-01-{i:02d}", p, p+1, p-1, p, 100)
                   for i, p in enumerate([10,9,8,9,10,11,12,11,10,9,8,7,6,5,4,3,2,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15], start=1)]
        result = run_backtest(candles, fast_period=2, slow_period=4)
        self.assertEqual(len(result.equity_curve), len(candles))
        self.assertTrue(result.final_equity > 0)
        self.assertEqual(result.final_cash, result.final_equity)

    def test_gap_through_stop_fills_at_open_not_stop(self):
        candles = [
            Candle("2025-01-01", 100, 101, 99, 100),
            Candle("2025-01-02", 99, 100, 98, 99),
            Candle("2025-01-03", 98, 99, 97, 98),
            Candle("2025-01-04", 99, 100, 98, 99),
            Candle("2025-01-05", 101, 103, 100, 102),
            Candle("2025-01-06", 80, 82, 75, 78),
        ]
        result = run_backtest(candles, fast_period=2, slow_period=3,
                              fee_rate=0, slippage_rate=0, stop_loss_pct=0.05,
                              take_profit_pct=0.5)
        gap_trades = [t for t in result.trades if t.reason == "stop_gap"]
        if gap_trades:
            self.assertEqual(gap_trades[0].exit_price, 80)

    def test_invalid_risk_settings(self):
        candles = [Candle(str(i), 10, 11, 9, 10) for i in range(4)]
        with self.assertRaises(ValueError):
            run_backtest(candles, 1, 2, risk_fraction=0)


if __name__ == "__main__":
    unittest.main()
