import unittest

from trading_intelligence.margin_scenarios import check_margin_affordability


class MarginScenarioTests(unittest.TestCase):
    def test_fixed_leverage_margin(self):
        result = check_margin_affordability(
            notional_per_lot_account_ccy=200000, lots=.1,
            leverage=200, equity=1000,
        )
        self.assertEqual(result.required_margin, 100)
        self.assertEqual(result.available_margin, 1000)
        self.assertTrue(result.affordable)

    def test_rejects_when_existing_margin_leaves_too_little(self):
        result = check_margin_affordability(
            notional_per_lot_account_ccy=200000, lots=1,
            leverage=200, equity=1000, used_margin=500,
        )
        self.assertEqual(result.required_margin, 1000)
        self.assertEqual(result.available_margin, 500)
        self.assertFalse(result.affordable)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            check_margin_affordability(
                notional_per_lot_account_ccy=200000, lots=0,
                leverage=200, equity=1000,
            )

    def test_rejects_non_finite_inputs(self):
        with self.assertRaises(ValueError):
            check_margin_affordability(
                notional_per_lot_account_ccy=float("inf"), lots=1,
                leverage=200, equity=1000,
            )


if __name__ == "__main__":
    unittest.main()
