import unittest
from trading_intelligence.data import Candle
from trading_intelligence.walk_forward import evaluate_walk_forward


class WalkForwardEvaluationTests(unittest.TestCase):
    def candles(self, n):
        values = [100 + ((i % 9) - 4) * 1.7 + i * .08 for i in range(n)]
        result = []
        for i, close in enumerate(values):
            result.append(Candle(f"2025-01-{i+1:02d}", close, close+0.8,
                                 close-0.8, close, 100))
        return result

    def test_runs_rolling_out_of_sample_folds_for_each_strategy(self):
        data = self.candles(36)
        report = evaluate_walk_forward(data, train_size=12, test_size=6,
                                       step_size=6, fee_rate=0,
                                       slippage_rate=0)
        self.assertEqual(set(report["strategies"]),
                         {"sma_crossover", "rsi_reversion", "breakout"})
        self.assertEqual(report["strategies"]["sma_crossover"]["aggregate"]["fold_count"], 4)
        self.assertTrue(report["protocol"]["folds_are_chronological"])
        self.assertTrue(report["protocol"]["parameters_are_frozen_inputs_not_optimized_here"])

    def test_test_folds_are_ordered_and_non_overlapping(self):
        data = self.candles(30)
        report = evaluate_walk_forward(data, 10, 5, 5, strategy_names=["breakout"])
        folds = report["strategies"]["breakout"]["folds"]
        self.assertEqual(len(folds), 4)
        for left, right in zip(folds, folds[1:]):
            self.assertLess(left["test_end"], right["test_start"])

    def test_rejects_insufficient_data_and_bad_windows(self):
        with self.assertRaises(ValueError):
            evaluate_walk_forward(self.candles(10), 8, 4)
        with self.assertRaises(ValueError):
            evaluate_walk_forward(self.candles(20), 5, 4, step_size=0)


if __name__ == "__main__":
    unittest.main()
