import unittest
from types import SimpleNamespace
from trading_intelligence.metrics import evaluate_performance


class PerformanceMetricsTests(unittest.TestCase):
    def test_benchmarks_and_trade_statistics(self):
        result = SimpleNamespace(
            trades=[SimpleNamespace(pnl=20), SimpleNamespace(pnl=-10)],
            equity_curve=[{"equity": 1000}, {"equity": 1010}, {"equity": 1005}],
            max_drawdown_pct=0.5,
            total_return_pct=0.5,
        )
        candles = [SimpleNamespace(close=100), SimpleNamespace(close=110)]
        report = evaluate_performance(result, candles)
        self.assertEqual(report["closed_trades"], 2)
        self.assertEqual(report["expectancy_per_trade"], 5)
        self.assertAlmostEqual(report["buy_and_hold_return_pct"], 10)
        self.assertEqual(report["no_trade_return_pct"], 0)
        self.assertIsNotNone(report["sharpe_ratio_annualized"])

    def test_zero_variance_sharpe_is_not_infinite(self):
        result = SimpleNamespace(
            trades=[], equity_curve=[{"equity": 100}, {"equity": 100}, {"equity": 100}],
            max_drawdown_pct=0, total_return_pct=0,
        )
        report = evaluate_performance(result, [SimpleNamespace(close=1)])
        self.assertIsNone(report["sharpe_ratio_annualized"])

    def test_rejects_invalid_periods(self):
        result = SimpleNamespace(trades=[], equity_curve=[{"equity": 100}],
                                 max_drawdown_pct=0, total_return_pct=0)
        with self.assertRaises(ValueError):
            evaluate_performance(result, [SimpleNamespace(close=1)], 0)


if __name__ == "__main__":
    unittest.main()
