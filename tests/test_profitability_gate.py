import unittest

from trading_intelligence.profitability_gate import assess_profitability_gate


class ProfitabilityGateTests(unittest.TestCase):
    def setUp(self):
        self.folds = [
            {"net_return_pct": 2.0, "expectancy_per_trade": 3.0,
             "closed_trades": 60, "max_drawdown_pct": 5.0},
            {"net_return_pct": 1.0, "expectancy_per_trade": 2.0,
             "closed_trades": 50, "max_drawdown_pct": 4.0},
            {"net_return_pct": 1.5, "expectancy_per_trade": 2.5,
             "closed_trades": 40, "max_drawdown_pct": 6.0},
        ]

    def assess(self, **kwargs):
        args = dict(
            folds=self.folds,
            stress_scenarios=[{"net_return_pct": 0.5}, {"net_return_pct": 0.2}],
            aggregate_net_return_pct=4.5,
            aggregate_expectancy_per_trade=2.5,
            aggregate_profit_factor=1.3,
            expectancy_ci_lower_bound=0.1,
            max_drawdown_limit_pct=10.0,
        )
        args.update(kwargs)
        return assess_profitability_gate(**args)

    def test_passes_only_when_all_evidence_is_positive(self):
        result = self.assess()
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(all(result["checks"].values()))

    def test_missing_confidence_bound_cannot_pass(self):
        result = self.assess(expectancy_ci_lower_bound=None)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["checks"]["expectancy_confidence_bound"])

    def test_adverse_cost_loss_fails(self):
        result = self.assess(stress_scenarios=[{"net_return_pct": -0.1}])
        self.assertFalse(result["checks"]["adverse_cost_robustness"])

    def test_insufficient_trades_fails(self):
        result = self.assess(folds=self.folds[:1])
        self.assertFalse(result["checks"]["minimum_trade_count"])

    def test_negative_fold_fails_consistency(self):
        folds = [dict(row) for row in self.folds]
        folds[0]["net_return_pct"] = -0.01
        folds[0]["expectancy_per_trade"] = -0.01
        result = self.assess(folds=folds)
        self.assertFalse(result["checks"]["positive_fold_consistency"])

    def test_requires_predeclared_drawdown_limit(self):
        with self.assertRaises(ValueError):
            assess_profitability_gate(
                self.folds, [{"net_return_pct": 0.5}],
                aggregate_net_return_pct=4.5,
                aggregate_expectancy_per_trade=2.5,
                aggregate_profit_factor=1.3,
                expectancy_ci_lower_bound=0.1,
            )

    def test_rejects_non_finite_metrics(self):
        folds = [dict(self.folds[0])]
        folds[0]["net_return_pct"] = float("nan")
        with self.assertRaises(ValueError):
            self.assess(folds=folds)


if __name__ == "__main__":
    unittest.main()
