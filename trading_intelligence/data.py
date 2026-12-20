"""CSV loading and candle validation with chronological UTC ordering."""
import csv
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class Candle:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


def _parse_timestamp(value):
    parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    # Treat naive timestamps consistently as UTC; preserve source text for display.
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def load_csv(path):
    candles, sortable_times = [], []
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"timestamp", "open", "high", "low", "close"}
        headers = {x.strip().lower() for x in reader.fieldnames or []}
        if "timestamp" not in headers and "datetime" in headers:
            headers.add("timestamp")
        if not reader.fieldnames or not required.issubset(headers):
            raise ValueError("CSV must contain timestamp (or datetime), open, high, low, close columns (volume optional)")
        for line, row in enumerate(reader, start=2):
            row = {str(k).strip().lower(): v for k, v in row.items()}
            if "timestamp" not in row and "datetime" in row:
                row["timestamp"] = row["datetime"]
            try:
                ts = row["timestamp"].strip()
                parsed_ts = _parse_timestamp(ts)
                o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
                v = float(row.get("volume") or 0)
            except (ValueError, TypeError, KeyError, OverflowError) as exc:
                raise ValueError(f"Invalid data on CSV line {line}: {exc}") from exc
            values = (o, h, l, c, v)
            if not all(math.isfinite(x) for x in values):
                raise ValueError(f"Non-finite OHLCV value on CSV line {line}")
            if min(o, h, l, c) <= 0 or v < 0 or l > min(o, c) or h < max(o, c) or h < l:
                raise ValueError(f"Invalid OHLCV values on CSV line {line}")
            candles.append(Candle(ts, o, h, l, c, v))
            sortable_times.append(parsed_ts)
    if len(candles) < 3:
        raise ValueError("At least 3 valid candles are required")
    if any(sortable_times[i] <= sortable_times[i-1] for i in range(1, len(sortable_times))):
        raise ValueError("Candles must be strictly ordered by timestamp (UTC)")
    return candles
