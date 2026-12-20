import unittest
from datetime import datetime, timedelta, timezone

from trading_intelligence.data import Candle
from trading_intelligence.multi_timeframe import analyze_multi_timeframe


def make_series(start, count, minutes, step=0.1, base=2000.0):
    result = []
    for i in range(count):
        price = base + i * step
        stamp = (start + timedelta(minutes=i * minutes)).isoformat()
        result.append(Candle(stamp, price, price + 0.2, price - 0.2, price, 1))
    return result


class MultiTimeframeTests(unittest.TestCase):
    def test_returns_wait_when_history_is_insufficient(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = analyze_multi_timeframe(
            make_series(start, 40, 240),
            make_series(start, 40, 60),
            make_series(start, 40, 15),
            make_series(start, 40, 5),
            trend_fast=2, trend_slow=5,
            breakout_lookback=3, trigger_fast=2, trigger_slow=4,
        )
        self.assertEqual(len(result), 40)
        self.assertEqual(result[0]["action"], "WAIT")
        self.assertEqual(result[0]["context"]["H4"]["reason"], "insufficient_history")

    def test_higher_timeframe_bar_is_only_visible_after_close(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = analyze_multi_timeframe(
            make_series(start, 8, 240),
            make_series(start, 12, 60),
            make_series(start, 20, 15),
            make_series(start, 49, 5),
            trend_fast=2, trend_slow=3,
            breakout_lookback=2, trigger_fast=1, trigger_slow=2,
        )
        first = result[0]
        self.assertEqual(first["context"]["H1"]["completed_bars"], 0)
        self.assertEqual(first["context"]["H4"]["completed_bars"], 0)
        at_four_hours = next(
            item for item in result
            if item["decision_time"] == "2025-01-01T04:00:00+00:00"
        )
        self.assertEqual(at_four_hours["context"]["H4"]["completed_bars"], 1)
        self.assertEqual(at_four_hours["context"]["H1"]["completed_bars"], 4)
        self.assertEqual(at_four_hours["context"]["M15"]["completed_bars"], 16)

    def test_unclosed_higher_timeframe_values_cannot_change_early_decision(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = make_series(start, 8, 240)
        h1 = make_series(start, 12, 60)
        m15 = make_series(start, 20, 15)
        m5 = make_series(start, 12, 5)
        kwargs = dict(trend_fast=2, trend_slow=3, breakout_lookback=2,
                      trigger_fast=1, trigger_slow=2)
        baseline = analyze_multi_timeframe(h4, h1, m15, m5, **kwargs)[0]
        # These first HTF bars have not closed at the first M5 decision.
        h4[0] = Candle(h4[0].timestamp, 9000, 9500, 8000, 9200, 1)
        h1[0] = Candle(h1[0].timestamp, 100, 200, 50, 150, 1)
        m15[0] = Candle(m15[0].timestamp, 5000, 6000, 4000, 5500, 1)
        changed = analyze_multi_timeframe(h4, h1, m15, m5, **kwargs)[0]
        self.assertEqual(changed, baseline)

    def test_rejects_unsorted_timeframe_data(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        h4 = make_series(start, 4, 240)
        h1 = make_series(start, 4, 60)
        m15 = make_series(start, 4, 15)
        m5 = make_series(start, 3, 5)
        m5[1], m5[2] = m5[2], m5[1]
        with self.assertRaises(ValueError):
            analyze_multi_timeframe(h4, h1, m15, m5)


    def test_decision_exposes_auditable_reason_codes_and_non_probability_evidence(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = analyze_multi_timeframe(
            make_series(start, 8, 240),
            make_series(start, 12, 60),
            make_series(start, 20, 15),
            make_series(start, 12, 5),
            trend_fast=2, trend_slow=3,
            breakout_lookback=2, trigger_fast=1, trigger_slow=2,
        )
        first = result[0]
        self.assertEqual(first["action"], "WAIT")
        self.assertIn("WAIT_INSUFFICIENT_HISTORY", first["reason_codes"])
        evidence = first["evidence"]
        self.assertEqual(
            evidence["bullish_votes"] + evidence["bearish_votes"] +
            evidence["neutral_votes"], 4
        )
        self.assertEqual(evidence["components_total"], 4)
        self.assertIn("not a probability", evidence["interpretation"])

    def test_buy_and_sell_decisions_require_four_way_alignment(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        result = analyze_multi_timeframe(
            make_series(start, 8, 240),
            make_series(start, 12, 60),
            make_series(start, 20, 15),
            make_series(start, 60, 5),
            trend_fast=2, trend_slow=3,
            breakout_lookback=2, trigger_fast=1, trigger_slow=2,
        )
        for item in result:
            if item["action"] in ("BUY", "SELL"):
                self.assertEqual(item["evidence"]["strongest_directional_alignment"], 4)
                self.assertIn(
                    item["reason_codes"][0],
                    ("BULLISH_FULL_ALIGNMENT", "BEARISH_FULL_ALIGNMENT")
                )

    def test_rejects_invalid_periods(self):
        with self.assertRaises(ValueError):
            analyze_multi_timeframe([], [], [], [], trend_fast=5, trend_slow=5)


if __name__ == "__main__":
    unittest.main()
