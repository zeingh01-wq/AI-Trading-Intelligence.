import unittest
from datetime import datetime, timezone

from trading_intelligence.data import Candle
from trading_intelligence.data_quality import (
    assess_feed_consistency,
    classify_gaps_with_session_calendar,
    summarize_observed_time_gaps,
)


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


class ObservedGapDiagnosticsTests(unittest.TestCase):
    def make(self, seconds):
        return [
            Candle(
                datetime.fromtimestamp(value, timezone.utc).isoformat(),
                100, 101, 99, 100, 1,
            )
            for value in seconds
        ]

    def test_describes_gaps_without_claiming_they_are_missing_data(self):
        data = self.make([0, 300, 3600, 3600 + 300, 4 * 86400])
        result = summarize_observed_time_gaps(data, "5m")
        self.assertEqual(result["observed_gap_count"], 2)
        self.assertEqual(result["duration_bucket_counts"]["over_30_minutes_to_6_hours"], 1)
        self.assertEqual(result["duration_bucket_counts"]["over_72_hours"], 1)
        self.assertIn("not distinguished", result["interpretation"])

    def test_exact_interval_gap_estimate_is_reported(self):
        result = summarize_observed_time_gaps(self.make([0, 900]), "5m")
        self.assertEqual(result["largest_gaps"][0]["estimated_missing_bars_if_continuous"], 2)

    def test_irregular_interval_does_not_claim_missing_bar_count(self):
        result = summarize_observed_time_gaps(self.make([0, 700]), "5m")
        self.assertIsNone(result["largest_gaps"][0]["estimated_missing_bars_if_continuous"])

    def test_rejects_unordered_timestamps(self):
        with self.assertRaises(ValueError):
            summarize_observed_time_gaps(self.make([300, 0]), "5m")

    def test_rejects_invalid_timeframe(self):
        with self.assertRaises(ValueError):
            summarize_observed_time_gaps(self.make([0, 300]), "0m")


class SessionCalendarGapTests(unittest.TestCase):
    def make(self, stamps):
        return [Candle(stamp, 100, 101, 99, 100, 1) for stamp in stamps]

    def calendar(self):
        return {
            "source": "test schedule fixture",
            "timezone": "UTC",
            "valid_from_utc": "2026-12-01T00:00:00Z",
            "valid_to_utc": "2027-01-01T00:00:00Z",
            "weekly_open_windows_utc": {
                str(day): ([[0, 1260]] if day == 4 else [[0, 1260], [1320, 1440]]) for day in range(5)
            },
        }

    def test_gap_inside_declared_daily_closure_is_not_called_missing(self):
        data = self.make(["2026-12-21T20:55:00Z", "2026-12-21T22:00:00Z"])
        result = classify_gaps_with_session_calendar(data, "5m", self.calendar())
        self.assertEqual(result["session_closure_consistent_count"], 1)
        self.assertEqual(result["possible_data_gap_count"], 0)

    def test_gap_during_open_session_is_flagged(self):
        data = self.make(["2026-12-21T20:40:00Z", "2026-12-21T21:00:00Z"])
        result = classify_gaps_with_session_calendar(data, "5m", self.calendar())
        self.assertEqual(result["possible_data_gap_count"], 1)
        self.assertEqual(result["gaps"][0]["expected_open_bars_absent"], 3)

    def test_weekend_closure_is_not_called_missing(self):
        data = self.make(["2026-12-25T20:55:00Z", "2026-12-28T00:00:00Z"])
        result = classify_gaps_with_session_calendar(data, "5m", self.calendar())
        self.assertEqual(result["session_closure_consistent_count"], 1)

    def test_explicit_holiday_date_closes_session(self):
        calendar = self.calendar()
        calendar["closed_dates_utc"] = ["2026-12-21"]
        data = self.make(["2026-12-21T10:00:00Z", "2026-12-21T10:20:00Z"])
        result = classify_gaps_with_session_calendar(data, "5m", calendar)
        self.assertEqual(result["session_closure_consistent_count"], 1)
 
    def test_rejects_timestamps_outside_profile_validity(self):
        data = self.make(["2026-11-30T23:55:00Z", "2026-12-01T00:05:00Z"])
        with self.assertRaises(ValueError):
            classify_gaps_with_session_calendar(data, "5m", self.calendar())

    def test_rejects_non_utc_or_overlapping_calendar(self):
        calendar = self.calendar()
        calendar["timezone"] = "America/New_York"
        data = self.make(["2026-12-21T10:00:00Z", "2026-12-21T10:10:00Z"])
        with self.assertRaises(ValueError):
            classify_gaps_with_session_calendar(data, "5m", calendar)
        calendar = self.calendar()
        calendar["weekly_open_windows_utc"]["0"] = [[0, 800], [700, 900]]
        with self.assertRaises(ValueError):
            classify_gaps_with_session_calendar(data, "5m", calendar)


if __name__ == "__main__":
    unittest.main()
