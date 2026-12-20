import unittest
from trading_intelligence.indicators import sma, rsi

class IndicatorTests(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(sma([1,2,3,4], 2), [None,1.5,2.5,3.5])
    def test_rsi_flat(self):
        self.assertEqual(rsi([5,5,5,5], 2)[2], 50.0)
    def test_rsi_rising(self):
        self.assertEqual(rsi([1,2,3,4], 2)[2], 100.0)
    def test_invalid_period(self):
        with self.assertRaises(ValueError): sma([1], 0)

if __name__ == "__main__": unittest.main()
