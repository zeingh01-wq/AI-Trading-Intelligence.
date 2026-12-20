"""Explicit quality gates and descriptive diagnostics for market data."""
import math
from datetime import datetime, timezone


def assess_feed_consistency(median_absolute_difference_pct, threshold_pct=0.1):
    """Classify price-feed agreement; never silently merge a mismatched pair."""
    value = float(median_absolute_difference_pct)
    threshold = float(threshold_pct)
    if not math.isfinite(value) or value < 0:
        raise ValueError("median absolute difference must be finite and non-negative")
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold must be finite and positive")
    passed = value <= threshold
    return {
        "status": "PASS" if passed else "MISMATCH_DO_NOT_MERGE",
        "median_absolute_difference_pct": value,
        "threshold_pct": threshold,
        "may_merge_feeds": passed,
        "research_scope": "cross_feed_research_allowed" if passed else "single_feed_only",
    }


def _timeframe_seconds(timeframe):
    if not isinstance(timeframe, str) or len(timeframe) < 2:
        raise ValueError("timeframe must look like 5m, 1h, or 1d")
    unit = timeframe[-1].lower()
    try:
        amount = int(timeframe[:-1])
    except ValueError as exc:
        raise ValueError("invalid timeframe amount") from exc
    factors = {"m": 60, "h": 3600, "d": 86400}
    if amount <= 0 or unit not in factors:
        raise ValueError("timeframe units must be m, h, or d")
    return amount * factors[unit]


def summarize_observed_time_gaps(candles, timeframe):
    """Describe elapsed-time gaps without assuming market-session calendars.

    A gap can be a normal market closure, a session break, or missing data.
    This function deliberately does not decide which one it is.
    """
    interval = _timeframe_seconds(timeframe)
    if not candles:
        raise ValueError("at least one candle is required")
    stamps = []
    for candle in candles:
        value = datetime.fromisoformat(candle.timestamp.strip().replace("Z", "+00:00"))
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        stamps.append(value.astimezone(timezone.utc))
    if any(stamps[i] <= stamps[i - 1] for i in range(1, len(stamps))):
        raise ValueError("candle timestamps must be strictly increasing")

    buckets = {
        "over_one_interval_to_30_minutes": 0,
        "over_30_minutes_to_6_hours": 0,
        "over_6_hours_to_72_hours": 0,
        "over_72_hours": 0,
    }
    gaps = []
    for previous, current in zip(stamps, stamps[1:]):
        elapsed = int((current - previous).total_seconds())
        if elapsed <= interval:
            continue
        missing = elapsed // interval - 1 if elapsed % interval == 0 else None
        if elapsed <= 1800:
            bucket = "over_one_interval_to_30_minutes"
        elif elapsed <= 21600:
            bucket = "over_30_minutes_to_6_hours"
        elif elapsed <= 259200:
            bucket = "over_6_hours_to_72_hours"
        else:
            bucket = "over_72_hours"
        buckets[bucket] += 1
        gaps.append({
            "after_utc": previous.isoformat(),
            "before_utc": current.isoformat(),
            "elapsed_hours": elapsed / 3600,
            "estimated_missing_bars_if_continuous": missing,
            "start_weekday_utc": previous.strftime("%A"),
            "end_weekday_utc": current.strftime("%A"),
            "duration_bucket": bucket,
        })

    largest = sorted(gaps, key=lambda item: item["elapsed_hours"], reverse=True)[:20]
    return {
        "timeframe": timeframe,
        "candle_count": len(candles),
        "observed_gap_count": len(gaps),
        "duration_bucket_counts": buckets,
        "largest_gaps": largest,
        "interpretation": (
            "Descriptive elapsed-time gaps only. Market closures and session breaks "
            "are not distinguished from missing data; apply a verified instrument "
            "session calendar before treating any gap as a data-quality failure."
        ),
    }
