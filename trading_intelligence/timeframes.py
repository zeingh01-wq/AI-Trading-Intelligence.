"""UTC candle interval validation and OHLCV resampling utilities."""
from datetime import datetime, timezone


def _utc(value):
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _seconds(value):
    if not isinstance(value, str) or len(value) < 2:
        raise ValueError("Timeframe must look like 5m, 1h, or 4h")
    unit = value[-1].lower()
    try:
        amount = int(value[:-1])
    except (TypeError, ValueError):
        raise ValueError("Invalid timeframe amount")
    if amount <= 0 or unit not in {"m", "h", "d"}:
        raise ValueError("Timeframe units must be m, h, or d")
    return amount * {"m": 60, "h": 3600, "d": 86400}[unit]


def inspect_candle_gaps(candles, timeframe):
    """Report missing expected bars; timestamps are interpreted as bar opens."""
    interval = _seconds(timeframe)
    if not candles:
        raise ValueError("At least one candle is required")
    times = [_utc(c.timestamp) for c in candles]
    if any(times[i] <= times[i-1] for i in range(1, len(times))):
        raise ValueError("Candle timestamps must be strictly increasing")
    gaps = []
    for previous, current in zip(times, times[1:]):
        delta = int((current - previous).total_seconds())
        if delta % interval:
            gaps.append({
                "after": previous.isoformat(),
                "before": current.isoformat(),
                "unexpected_delta_seconds": delta,
            })
        elif delta > interval:
            gaps.append({
                "after": previous.isoformat(),
                "before": current.isoformat(),
                "missing_bars": delta // interval - 1,
            })
    return {
        "timeframe": timeframe,
        "candle_count": len(candles),
        "gap_count": len(gaps),
        "missing_bar_count": sum(g.get("missing_bars", 0) for g in gaps),
        "gaps": gaps,
        "warning": "Market closures and session breaks must be distinguished from missing data before scoring data quality."
    }


def resample_candles(candles, source_timeframe, target_timeframe):
    """Aggregate complete, contiguous UTC bars; discard incomplete target buckets."""
    from .data import Candle

    source_seconds = _seconds(source_timeframe)
    target_seconds = _seconds(target_timeframe)
    if target_seconds <= source_seconds or target_seconds % source_seconds:
        raise ValueError("Target timeframe must be a larger exact multiple of source timeframe")
    if not candles:
        raise ValueError("At least one candle is required")

    parsed = [_utc(c.timestamp) for c in candles]
    if any(parsed[i] <= parsed[i-1] for i in range(1, len(parsed))):
        raise ValueError("Candle timestamps must be strictly increasing")
    if any(int(t.timestamp()) % source_seconds for t in parsed):
        raise ValueError("Source timestamps must align to UTC timeframe boundaries")

    groups = {}
    for candle, stamp in zip(candles, parsed):
        bucket = int(stamp.timestamp()) // target_seconds * target_seconds
        groups.setdefault(bucket, []).append(candle)

    output = []
    expected = target_seconds // source_seconds
    for bucket in sorted(groups):
        group = groups[bucket]
        if len(group) != expected:
            continue
        group_times = [_utc(c.timestamp) for c in group]
        if any((group_times[i] - group_times[i-1]).total_seconds() != source_seconds
               for i in range(1, len(group_times))):
            continue
        if int(group_times[0].timestamp()) != bucket:
            continue
        timestamp = datetime.fromtimestamp(bucket, timezone.utc).isoformat()
        output.append(Candle(
            timestamp=timestamp,
            open=group[0].open,
            high=max(c.high for c in group),
            low=min(c.low for c in group),
            close=group[-1].close,
            volume=sum(c.volume for c in group),
        ))
    if not output:
        raise ValueError("No complete target candles could be formed")
    return output
