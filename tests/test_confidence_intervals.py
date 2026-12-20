import unittest

from trading_intelligence.confidence_intervals import moving_block_bootstrap_expectancy


class MovingBlockBootstrapTests(unittest.TestCase):
    def test_deterministic_and_reports_declared_method(self):
        pnls = [2.0, 2.5, -1.0, -0.5, 3.0, 2.0, -1.5, 4.0] * 4
        first = moving_block_bootstrap_expectancy(
            pnls, block_length=3, bootstrap_samples=1200, seed=7
        )
        second = moving_block_bootstrap_expectancy(
            pnls, block_length=3, bootstrap_samples=1200, seed=7
        )
        self.assertEqual(first, second)
        self.assertEqual(first["block_length"], 3)
        self.assertEqual(first["resampling_unit"],
                         "contiguous_chronological_trade_blocks")
        self.assertLessEqual(first["expectancy_ci_lower_bound"],
                             first["expectancy_ci_upper_bound"])

    def test_constant_positive_series_has_positive_interval(self):
        result = moving_block_bootstrap_expectancy(
            [2.0] * 20, block_length=4, bootstrap_samples=1000
        )
        self.assertEqual(result["expectancy_ci_lower_bound"], 2.0)
        self.assertEqual(result["expectancy_ci_upper_bound"], 2.0)

    def test_rejects_invalid_data_and_settings(self):
        for values in ([1.0], [1.0, float("nan")]):
            with self.assertRaises(ValueError):
                moving_block_bootstrap_expectancy(values)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_expectancy([1.0, 2.0], block_length=3)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_expectancy([1.0, 2.0], bootstrap_samples=999)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_expectancy([1.0, 2.0], confidence_level=1.0)


if __name__ == "__main__":
    unittest.main()
