# XAUUSD manual CSV import

This project deliberately has no paid data dependency and does not silently choose a vendor. Supply a CSV file you are permitted to use. `load_xauusd_csv(path, timeframe)` validates the file and returns candles plus a quality/provenance report.

Required columns: `timestamp,open,high,low,close`; `volume` is optional; `symbol` is optional but, when present, every row must say `XAUUSD`.

Rules:
- Timestamps must be ISO-8601 with an explicit UTC offset (for example `2025-01-01T10:15:00Z` or `2025-01-01T12:15:00+02:00`).
- Timestamps represent candle-open times and must align to the requested UTC timeframe.
- Duplicate, unordered, malformed, non-finite, or invalid OHLC rows are rejected.
- Detected gaps are reported, not auto-filled. Check trading sessions, weekends, holidays, broker rollover, and daylight-saving conventions before treating a gap as missing market data.
- The tool does not verify vendor identity, source accuracy, historical coverage, or redistribution rights. Keep the original source and export settings with your research notes.

Example:
```python
from trading_intelligence.market_data import load_xauusd_csv
dataset = load_xauusd_csv("XAUUSD_M15.csv", "15m")
print(dataset["quality"])
candles = dataset["candles"]
```

No real XAUUSD dataset is bundled or downloaded. The repository's sample candles remain synthetic fixtures, not evidence of a tradable edge.
