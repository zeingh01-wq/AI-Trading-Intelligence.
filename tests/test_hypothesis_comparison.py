import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.hypothesis_comparison import compare_hypotheses


def candles(count=500):
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    values = []
    price = 2000.0
    for i in range(count):
        change = ((i % 23) - 11) * 0.08
        opened = price
        close = max(1.0, opened + change)
        high = max(opened, close) + 0.2
        low = min(opened, close) - 0.2
        stamp = (start + timedelta(minutes=5*i)).isoformat()
        values.append(Candle(stamp, opened, high, low, close, 100 + (i % 13)*10))
        price = close
    return values


class HypothesisComparisonTests(unittest.TestCase):
    def test_compares_independent_hypotheses_with_same_costs(self):
        report = compare_hypotheses(
            candles(), hypothesis_names=["wyckoff_spring_upthrust", "quant_sma_crossover"],
            fee_rate=0, spread_bps=0, slippage_bps=0,
        )
        self.assertEqual(set(report["hypotheses"]), {
            "wyckoff_spring_upthrust", "quant_sma_crossover"
        })
        self.assertTrue(report["protocol"]["independent_runs"])
        for result in report["hypotheses"].values():
            self.assertEqual(result["initial_cash"], 10000.0)
            self.assertIn("total_return_pct", result)

    def test_default_commission_matches_exness_standard_zero_commission(self):
        default = compare_hypotheses(
            candles(), hypothesis_names=["quant_sma_crossover"],
            spread_bps=0, slippage_bps=0,
        )
        explicit_zero = compare_hypotheses(
            candles(), hypothesis_names=["quant_sma_crossover"],
            fee_rate=0.0, spread_bps=0, slippage_bps=0,
        )
        self.assertEqual(
            default["hypotheses"]["quant_sma_crossover"]["total_return_pct"],
            explicit_zero["hypotheses"]["quant_sma_crossover"]["total_return_pct"],
        )

    def test_rejects_duplicate_hypotheses(self):
        with self.assertRaises(ValueError):
            compare_hypotheses(candles(), ["quant_sma_crossover", "quant_sma_crossover"])


if __name__ == "__main__":
    unittest.main()
