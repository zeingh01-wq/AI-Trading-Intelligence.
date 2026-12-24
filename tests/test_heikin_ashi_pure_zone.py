import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "run_heikin_ashi_pure_zone_study.py"
spec = importlib.util.spec_from_file_location("ha_pure_zone", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class FavorableTargetTests(unittest.TestCase):
    def test_buy_target_is_above_entry(self):
        self.assertEqual(module.favorable_target(100.0, 1, 5.0, 2.0), 110.0)

    def test_sell_target_is_below_entry(self):
        self.assertEqual(module.favorable_target(100.0, -1, 5.0, 2.0), 90.0)

    def test_rejects_invalid_risk(self):
        with self.assertRaises(ValueError):
            module.favorable_target(100.0, 1, 0.0, 1.0)


if __name__ == "__main__":
    unittest.main()
