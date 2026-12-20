"""Strict, free/manual CSV ingestion checks for XAUUSD research data."""
import csv
from pathlib import Path

from .data import _parse_timestamp, load_csv
from .timeframes import _seconds, inspect_candle_gaps


def load_xauusd_csv(path, timeframe, expected_symbol="XAUUSD"):
    """Load a user-supplied XAUUSD CSV and return candles plus provenance checks.

    No provider is contacted. Timestamps must include an explicit UTC offset;
    the input file must use one candle-open timestamp per row.
    """
    interval = _seconds(timeframe)
    path = Path(path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV header is required")
        fields = {name.strip().lower() for name in reader.fieldnames}
        if "symbol" in fields:
            for row_number, row in enumerate(reader, start=2):
                normalized_row = {str(key).strip().lower(): value for key, value in row.items()}
                symbol = (normalized_row.get("symbol") or "").strip().upper()
                if symbol != expected_symbol.upper():
                    raise ValueError(
                        f"Unexpected symbol on CSV line {row_number}: {symbol or 'empty'}; "
                        f"expected {expected_symbol.upper()}"
                    )

    candles = load_csv(path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row_number, row in enumerate(csv.DictReader(handle), start=2):
            normalized_row = {str(key).strip().lower(): value for key, value in row.items()}
            stamp = (normalized_row.get("timestamp") or normalized_row.get("datetime") or "").strip()
            parsed = _parse_timestamp(stamp)
            # ISO strings without an offset are accepted by generic CSV loading,
            # but are ambiguous for instrument-specific market data.
            if not (stamp.endswith("Z") or "+" in stamp[10:] or "-" in stamp[10:]):
                raise ValueError(
                    f"Timezone offset is required on XAUUSD CSV line {row_number}"
                )
            if int(parsed.timestamp()) % interval:
                raise ValueError(
                    f"Timestamp is not aligned to {timeframe} UTC boundary on CSV line {row_number}"
                )

    gaps = inspect_candle_gaps(candles, timeframe)
    return {
        "symbol": expected_symbol.upper(),
        "timeframe": timeframe,
        "source_file": path.name,
        "timestamp_convention": "candle_open",
        "timezone": "UTC-normalized; explicit source offset required",
        "candles": candles,
        "quality": {
            "rows": len(candles),
            "gap_count": gaps["gap_count"],
            "missing_bar_count": gaps["missing_bar_count"],
            "gaps": gaps["gaps"],
            "warning": (
                "Gap detection is mechanical. Confirm broker sessions, weekend closures, "
                "daylight-saving conventions, and source provenance before interpreting gaps."
            ),
        },
        "provenance_warning": (
            "The program does not verify the vendor, authenticity, completeness, "
            "or licensing of this file. No market data was downloaded."
        ),
    }
