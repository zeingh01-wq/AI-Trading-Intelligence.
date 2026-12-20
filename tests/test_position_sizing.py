import unittest

from trading_intelligence.position_sizing import (
    ContractSpec, size_xauusd_position,
)


class PositionSizingTests(unittest.TestCase):
    def setUp(self):
        self.spec = ContractSpec(
            contract_size=100,
            tick_size=0.01,
            tick_value_per_lot=1.0,
            lot_step=0.01,
            min_lot=0.01,
            max_lot=100.0,
        )

    def test_sizes_down_to_lot_step_and_respects_risk_budget(self):
        result = size_xauusd_position(
            equity=10000, risk_fraction=0.01, entry_price=2000,
            stop_price=1990, spec=self.spec, spread_price=0.02,
            slippage_price=0.01, commission_per_lot_per_side=3,
        )
        self.assertTrue(result.accepted)
        self.assertAlmostEqual(result.lots * 100, round(result.lots * 100))
        self.assertLessEqual(
            result.estimated_stop_loss + result.estimated_round_trip_cost,
            result.risk_budget + 1e-9,
        )

    def test_rejects_when_minimum_lot_breaks_risk_limit(self):
        spec = ContractSpec(100, .01, 1, .1, .1, 100)
        result = size_xauusd_position(
            equity=10, risk_fraction=.001, entry_price=2000,
            stop_price=1990, spec=spec,
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.lots, 0)
        self.assertEqual(result.reason, "minimum_lot_exceeds_risk_budget")

    def test_caps_at_broker_maximum(self):
        spec = ContractSpec(100, .01, .01, .01, .01, .05)
        result = size_xauusd_position(
            equity=1_000_000, risk_fraction=.5, entry_price=2000,
            stop_price=1999, spec=spec,
        )
        self.assertTrue(result.accepted)
        self.assertAlmostEqual(result.lots, .05)

    def test_rejects_missing_or_invalid_contract_specs(self):
        with self.assertRaises(TypeError):
            size_xauusd_position(
                equity=1000, risk_fraction=.01, entry_price=2000,
                stop_price=1990, spec=None,
            )
        invalid = ContractSpec(100, .01, 1, .01, .1, .05)
        with self.assertRaises(ValueError):
            size_xauusd_position(
                equity=1000, risk_fraction=.01, entry_price=2000,
                stop_price=1990, spec=invalid,
            )

    def test_rejects_nonfinite_inputs(self):
        with self.assertRaises(ValueError):
            size_xauusd_position(
                equity=float("nan"), risk_fraction=.01, entry_price=2000,
                stop_price=1990, spec=self.spec,
            )


if __name__ == "__main__":
    unittest.main()
