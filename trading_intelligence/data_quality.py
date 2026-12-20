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


def classify_gaps_with_session_calendar(candles, timeframe, calendar):
    """Classify gaps using an explicitly supplied UTC weekly session calendar.

    calendar = {
        "source": "provider/instrument specification",
        "timezone": "UTC",
        "weekly_open_windows_utc": {
            "0": [[0, 1260], [1320, 1440]],  # Monday, minutes since midnight
            ...
        },
        "closed_dates_utc": ["2026-12-25"],
        "closed_intervals_utc": [
            {"start": "2026-12-24T17:00:00Z",
             "end": "2026-12-24T21:00:00Z"}
        ]
    }

    Windows are start-inclusive/end-exclusive and must be split at midnight.
    The caller is responsible for selecting the correct seasonal calendar.
    """
    if not isinstance(calendar, dict) or not str(calendar.get("source", "")).strip():
        raise ValueError("calendar must identify its source")
    if calendar.get("timezone") != "UTC":
        raise ValueError("calendar timezone must be UTC")
    weekly = calendar.get("weekly_open_windows_utc")
    if not isinstance(weekly, dict):
        raise ValueError("weekly_open_windows_utc is required")
    try:
        valid_from = datetime.fromisoformat(calendar["valid_from_utc"].replace("Z", "+00:00"))
        valid_to = datetime.fromisoformat(calendar["valid_to_utc"].replace("Z", "+00:00"))
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("calendar requires ISO valid_from_utc and valid_to_utc") from exc
    if valid_from.tzinfo is None or valid_to.tzinfo is None or valid_to <= valid_from:
        raise ValueError("calendar validity bounds must be timezone-aware and increasing")
    valid_from = valid_from.astimezone(timezone.utc)
    valid_to = valid_to.astimezone(timezone.utc)

    normalized = {}
    for day_key, windows in weekly.items():
        try:
            day = int(day_key)
        except (TypeError, ValueError) as exc:
            raise ValueError("weekday keys must be integers 0..6") from exc
        if day < 0 or day > 6 or not isinstance(windows, list):
            raise ValueError("invalid weekday or windows")
        checked = []
        for window in windows:
            if not isinstance(window, (list, tuple)) or len(window) != 2:
                raise ValueError("each open window must be [start_minute, end_minute]")
            start, end = window
            if (not isinstance(start, int) or not isinstance(end, int)
                    or start < 0 or end > 1440 or start >= end):
                raise ValueError("open window bounds must satisfy 0 <= start < end <= 1440")
            checked.append((start, end))
        normalized[day] = sorted(checked)

    for day, windows in normalized.items():
        for left, right in zip(windows, windows[1:]):
            if left[1] > right[0]:
                raise ValueError("weekly open windows must not overlap")

    closed_dates = set(calendar.get("closed_dates_utc", []))
    for value in closed_dates:
        try:
            datetime.fromisoformat(value)
        except (TypeError, ValueError) as exc:
            raise ValueError("closed dates must be ISO dates") from exc

    closed_intervals = []
    for item in calendar.get("closed_intervals_utc", []):
        try:
            start = datetime.fromisoformat(item["start"].replace("Z", "+00:00"))
            end = datetime.fromisoformat(item["end"].replace("Z", "+00:00"))
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError("closed intervals require ISO start/end timestamps") from exc
        if start.tzinfo is None or end.tzinfo is None or end <= start:
            raise ValueError("closed intervals must be timezone-aware and end after start")
        closed_intervals.append((start.astimezone(timezone.utc), end.astimezone(timezone.utc)))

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
    if stamps[0] < valid_from or stamps[-1] >= valid_to:
        raise ValueError("all candle timestamps must fall within the calendar validity window")

    def is_open(stamp):
        if stamp.date().isoformat() in closed_dates:
            return False
        if any(start <= stamp < end for start, end in closed_intervals):
            return False
        minute = stamp.hour * 60 + stamp.minute
        return any(start <= minute < end for start, end in normalized.get(stamp.weekday(), []))

    gaps = []
    for previous, current in zip(stamps, stamps[1:]):
        if (current - previous).total_seconds() <= interval:
            continue
        expected = []
        cursor = previous.timestamp() + interval
        stop = current.timestamp()
        while cursor < stop:
            stamp = datetime.fromtimestamp(cursor, timezone.utc)
            if is_open(stamp):
                expected.append(stamp)
            cursor += interval
        gaps.append({
            "after_utc": previous.isoformat(),
            "before_utc": current.isoformat(),
            "elapsed_hours": (current - previous).total_seconds() / 3600,
            "expected_open_bars_absent": len(expected),
            "classification": "POSSIBLE_DATA_GAP" if expected else "SESSION_CLOSURE_CONSISTENT",
            "first_expected_open_bar_utc": expected[0].isoformat() if expected else None,
            "last_expected_open_bar_utc": expected[-1].isoformat() if expected else None,
        })

    return {
        "calendar_source": calendar["source"],
        "timezone": "UTC",
        "valid_from_utc": valid_from.isoformat(),
        "valid_to_utc": valid_to.isoformat(),
        "timeframe": timeframe,
        "observed_gap_count": len(gaps),
        "possible_data_gap_count": sum(item["expected_open_bars_absent"] > 0 for item in gaps),
        "session_closure_consistent_count": sum(item["expected_open_bars_absent"] == 0 for item in gaps),
        "gaps": gaps,
        "warning": "Classification is only as reliable as the supplied source calendar, seasonal validity dates, holiday exceptions, and timestamp convention.",
    }
