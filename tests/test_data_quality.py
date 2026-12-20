import unittest

from trading_intelligence.data_quality import assess_feed_consistency


class FeedConsistencyGateTests(unittest.TestCase):
    def test_difference_below_threshold_passes(self):
        result = assess_feed_consistency(0.08, 0.1)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["may_merge_feeds"])
        self.assertEqual(result["research_scope"], "cross_feed_research_allowed")

    def test_difference_above_threshold_blocks_merging(self):
        result = assess_feed_consistency(0.3405, 0.1)
        self.assertEqual(result["status"], "MISMATCH_DO_NOT_MERGE")
        self.assertFalse(result["may_merge_feeds"])
        self.assertEqual(result["research_scope"], "single_feed_only")

    def test_boundary_is_inclusive(self):
        self.assertTrue(assess_feed_consistency(0.1, 0.1)["may_merge_feeds"])

    def test_invalid_values_are_rejected(self):
        for value in (-0.1, float("nan"), float("inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    assess_feed_consistency(value)
        with self.assertRaises(ValueError):
            assess_feed_consistency(0.1, 0)


if __name__ == "__main__":
    unittest.main()
