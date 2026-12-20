# CSV data format

The engine reads UTF-8 CSV with a header containing:

- `timestamp`: ISO date or timestamp (strictly increasing; one row per candle).
- `open`, `high`, `low`, `close`: numeric prices.
- `volume`: optional numeric volume (defaults to zero).

Example header: `timestamp,open,high,low,close,volume`

Rows must satisfy `low <= min(open, close) <= max(open, close) <= high`. Negative values and duplicate/out-of-order timestamps are rejected. Use consistent intervals and a single instrument per file. The engine does not download data or verify its source.
