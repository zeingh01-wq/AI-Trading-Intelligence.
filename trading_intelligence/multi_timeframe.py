"""Causal multi-timeframe XAUUSD decision engine (research only).

H4/H1 define directional context, M15 defines a breakout setup, and M5
provides a moving-average trigger. A higher-timeframe candle is visible only
after its close time. Decisions are emitted at the M5 candle close; this module
does not place or simulate orders.
"""
from datetime import timedelta
from bisect import bisect_right

from .indicators import sma
from .timeframes import _seconds, _utc


def _validate_series(candles, timeframe, label):
    if not candles:
        raise ValueError(f"{label} candles are required")
    stamps = [_utc(c.timestamp) for c in candles]
    interval = _seconds(timeframe)
    if any(stamps[i] <= stamps[i - 1] for i in range(1, len(stamps))):
        raise ValueError(f"{label} timestamps must be strictly increasing")
    if any(int(stamp.timestamp()) % interval for stamp in stamps):
        raise ValueError(f"{label} timestamps must align to {timeframe} UTC opens")
    return stamps


def _completed_count(stamps, decision_time, timeframe):
    interval = _seconds(timeframe)
    latest_open = decision_time - timedelta(seconds=interval)
    return bisect_right(stamps, latest_open)


def _trend(candles, fast_period, slow_period):
    if len(candles) < slow_period:
        return 0, "insufficient_history"
    closes = [c.close for c in candles]
    fast = sma(closes, fast_period)[-1]
    slow = sma(closes, slow_period)[-1]
    if fast > slow and closes[-1] > slow:
        return 1, "bullish_sma_alignment"
    if fast < slow and closes[-1] < slow:
        return -1, "bearish_sma_alignment"
    return 0, "mixed_or_neutral"


def _breakout(candles, lookback):
    if len(candles) <= lookback:
        return 0, "insufficient_history"
    last = candles[-1]
    prior = candles[-lookback - 1:-1]
    if last.close > max(c.high for c in prior):
        return 1, "close_above_prior_range"
    if last.close < min(c.low for c in prior):
        return -1, "close_below_prior_range"
    return 0, "no_confirmed_breakout"


def _m5_trigger(candles, fast_period, slow_period):
    if len(candles) < slow_period + 1:
        return 0, "insufficient_history"
    closes = [c.close for c in candles]
    fast = sma(closes, fast_period)
    slow = sma(closes, slow_period)
    previous = len(candles) - 2
    current = len(candles) - 1
    if None in (fast[previous], slow[previous], fast[current], slow[current]):
        return 0, "insufficient_history"
    if fast[current] > slow[current] and fast[previous] <= slow[previous]:
        return 1, "bullish_m5_cross"
    if fast[current] < slow[current] and fast[previous] >= slow[previous]:
        return -1, "bearish_m5_cross"
    return 0, "no_fresh_m5_cross"


def analyze_multi_timeframe(h4, h1, m15, m5, *,
                            trend_fast=10, trend_slow=30,
                            breakout_lookback=20,
                            trigger_fast=5, trigger_slow=13):
    """Return one BUY/SELL/WAIT research decision per completed M5 candle.

    All input timestamps represent candle opens. H4/H1/M15 context is restricted
    to bars whose close is no later than the M5 decision timestamp.
    """
    if not 0 < trend_fast < trend_slow:
        raise ValueError("Require 0 < trend_fast < trend_slow")
    if not 0 < trigger_fast < trigger_slow:
        raise ValueError("Require 0 < trigger_fast < trigger_slow")
    if breakout_lookback <= 0:
        raise ValueError("breakout_lookback must be positive")

    h4_times = _validate_series(h4, "4h", "H4")
    h1_times = _validate_series(h1, "1h", "H1")
    m15_times = _validate_series(m15, "15m", "M15")
    m5_times = _validate_series(m5, "5m", "M5")

    decisions = []
    for index, (candle, opened) in enumerate(zip(m5, m5_times)):
        decision_time = opened + timedelta(minutes=5)
        h4_count = _completed_count(h4_times, decision_time, "4h")
        h1_count = _completed_count(h1_times, decision_time, "1h")
        m15_count = _completed_count(m15_times, decision_time, "15m")
        h4_done = h4[max(0, h4_count - trend_slow):h4_count]
        h1_done = h1[max(0, h1_count - trend_slow):h1_count]
        m15_done = m15[max(0, m15_count - breakout_lookback - 1):m15_count]
        m5_count = index + 1
        m5_done = m5[max(0, m5_count - trigger_slow - 1):m5_count]

        h4_dir, h4_reason = _trend(h4_done, trend_fast, trend_slow)
        h1_dir, h1_reason = _trend(h1_done, trend_fast, trend_slow)
        setup, setup_reason = _breakout(m15_done, breakout_lookback)
        trigger, trigger_reason = _m5_trigger(
            m5_done, trigger_fast, trigger_slow
        )

        if h4_dir == h1_dir == setup == trigger == 1:
            action = "BUY"
            reason = "H4_H1_M15_M5_bullish_alignment"
        elif h4_dir == h1_dir == setup == trigger == -1:
            action = "SELL"
            reason = "H4_H1_M15_M5_bearish_alignment"
        else:
            action = "WAIT"
            reason = "timeframes_not_fully_aligned"

        directions = (h4_dir, h1_dir, setup, trigger)
        bullish_votes = directions.count(1)
        bearish_votes = directions.count(-1)
        neutral_votes = directions.count(0)
        evidence_score = max(bullish_votes, bearish_votes)
        reason_codes = []
        if action == "BUY":
            reason_codes.append("BULLISH_FULL_ALIGNMENT")
        elif action == "SELL":
            reason_codes.append("BEARISH_FULL_ALIGNMENT")
        else:
            if any(code == "insufficient_history" for code in
                   (h4_reason, h1_reason, setup_reason, trigger_reason)):
                reason_codes.append("WAIT_INSUFFICIENT_HISTORY")
            if h4_dir and h1_dir and h4_dir != h1_dir:
                reason_codes.append("WAIT_HIGHER_TIMEFRAME_CONFLICT")
            if setup == 0:
                reason_codes.append("WAIT_NO_M15_BREAKOUT")
            if trigger == 0:
                reason_codes.append("WAIT_NO_M5_TRIGGER")
            if not reason_codes:
                reason_codes.append("WAIT_PARTIAL_ALIGNMENT")

        decisions.append({
            "decision_time": decision_time.isoformat(),
            "action": action,
            "reason": reason,
            "reason_codes": reason_codes,
            "evidence": {
                "bullish_votes": bullish_votes,
                "bearish_votes": bearish_votes,
                "neutral_votes": neutral_votes,
                "strongest_directional_alignment": evidence_score,
                "components_total": 4,
                "interpretation": (
                    "Rule-agreement count only; not a probability, calibrated "
                    "confidence, or estimate of future profitability."
                ),
            },
            "context": {
                "H4": {"direction": h4_dir, "reason": h4_reason,
                       "completed_bars": h4_count},
                "H1": {"direction": h1_dir, "reason": h1_reason,
                       "completed_bars": h1_count},
                "M15": {"direction": setup, "reason": setup_reason,
                        "completed_bars": m15_count},
                "M5": {"direction": trigger, "reason": trigger_reason,
                       "completed_bars": m5_count},
            },
            "execution_note": (
                "Research decision at M5 close only; any future simulator must "
                "execute no earlier than the next M5 open and apply spread, "
                "commission, slippage, and broker contract specifications."
            ),
        })
    return decisions
