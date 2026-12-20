import unittest
from trading_intelligence.data import Candle
from trading_intelligence.signal_backtest import run_signal_backtest
from trading_intelligence.strategy_registry import STRATEGY_REGISTRY, generate_registered_signals
from trading_intelligence.strategy_comparison import compare_strategies


class GenericSignalBacktestTests(unittest.TestCase):
    def candles(self, prices):
        return [Candle(f"2025-01-{i+1:02d}", p, p*1.01, p*.99, p, 10)
                for i, p in enumerate(prices)]

    def test_signal_executes_on_next_bar_open(self):
        data = self.candles([100, 100, 102, 103, 104])
        result = run_signal_backtest(data, [0, 1, 0, -1, 0],
                                     fee_rate=0, slippage_rate=0,
                                     stop_loss_pct=.5, take_profit_pct=2)
        self.assertEqual(len(result.trades), 1)
        self.assertEqual(result.trades[0].entry_time, data[2].timestamp)
        self.assertEqual(result.trades[0].entry_price, data[2].open)

    def test_same_bar_stop_and_target_uses_stop(self):
        data = [
            Candle("2025-01-01", 100, 101, 99, 100),
            Candle("2025-01-02", 100, 101, 99, 100),
            Candle("2025-01-03", 100, 101, 99, 100),
            Candle("2025-01-04", 100, 120, 80, 100),
        ]
        result = run_signal_backtest(data, [0, 1, 0, 0], fee_rate=0,
                                     slippage_rate=0, stop_loss_pct=.05,
                                     take_profit_pct=.05)
        self.assertEqual(result.trades[0].reason, "stop_loss")

    def test_rejects_bad_signals(self):
        with self.assertRaises(ValueError):
            run_signal_backtest(self.candles([1, 2, 3]), [0, 2, 0])

    def test_registry_and_comparison_include_independent_strategies(self):
        data = self.candles([10,9,8,9,11,13,12,10,8,7,8,9,10,11,12,13,12,11,10,9,8,9,10,11,12,13,14,15,14,13,12,11])
        self.assertEqual(set(STRATEGY_REGISTRY), {"sma_crossover", "rsi_reversion", "breakout"})
        report = compare_strategies(data)
        self.assertEqual(set(report["strategies"]), set(STRATEGY_REGISTRY))
        self.assertTrue(report["comparison_rules"]["signals_execute_next_bar_open"])
        self.assertFalse(report["comparison_rules"]["parameter_optimization_performed"])

    def test_unknown_strategy_rejected(self):
        with self.assertRaises(ValueError):
            generate_registered_signals(self.candles([1,2,3]), "imaginary")


if __name__ == "__main__":
    unittest.main()
