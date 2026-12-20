"""CSV loading and candle validation."""
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

@dataclass(frozen=True)
class Candle:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0

def load_csv(path):
    candles = []
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"timestamp", "open", "high", "low", "close"}
        if not reader.fieldnames or not required.issubset({x.strip().lower() for x in reader.fieldnames}):
            raise ValueError("CSV must contain timestamp, open, high, low, close columns (volume optional)")
        for line, row in enumerate(reader, start=2):
            row = {str(k).strip().lower(): v for k, v in row.items()}
            try:
                ts = row["timestamp"].strip()
                # Accept ISO dates/timestamps; preserve original text for reporting.
                datetime.fromisoformat(ts.replace("Z", "+00:00"))
                o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
                v = float(row.get("volume") or 0)
            except (ValueError, TypeError, KeyError) as exc:
                raise ValueError(f"Invalid data on CSV line {line}: {exc}") from exc
            if min(o, h, l, c, v) < 0 or l > min(o, c) or h < max(o, c) or h < l:
                raise ValueError(f"Invalid OHLCV values on CSV line {line}")
            candles.append(Candle(ts, o, h, l, c, v))
    if len(candles) < 3:
        raise ValueError("At least 3 valid candles are required")
    if any(candles[i].timestamp <= candles[i-1].timestamp for i in range(1, len(candles))):
        raise ValueError("Candles must be strictly ordered by timestamp")
    return candles
