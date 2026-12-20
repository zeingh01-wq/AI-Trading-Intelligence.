# Dukascopy cross-feed validation

The optional GitHub Actions workflow downloads the same 2026-03-26 through 2026-09-26 XAUUSD M5 window from Dukascopy's public bid feed using `dukascopy-node@1.52.0`, then compares it with the GetData public sample.

It calculates exact timestamp overlap, coverage, close-price correlation, absolute price differences, and reruns the frozen multi-timeframe, twelve rule-based, and three fold-local ML hypotheses on the Dukascopy series.

## Important distinctions

- Dukascopy's CLI/library is open source under MIT; this does not mean the market data itself is licensed under MIT.
- The downloaded Dukascopy candles are bid-side; the simulator approximates spread and execution with fixed cost assumptions.
- The GetData sample's upstream provider is not fully documented here. A cross-feed price comparison is a useful consistency check, but not proof of independent venues.
- Only exact common UTC candle-open timestamps are compared.
- This workflow does not commit raw data to the repository; it uploads summary reports as a 30-day artifact.
- The output is research-only. It does not authorize live trading or establish a profitable edge. A first matched-window audit found a large, time-varying price discrepancy between the GetData sample and Dukascopy bid candles; the two series are therefore flagged as non-interchangeable and must not be concatenated or pooled without resolving the cause. High correlation alone does not make price levels equivalent.

Run manually from GitHub Actions → `XAUUSD Dukascopy cross-feed validation` → `Run workflow`, or let the weekly schedule refresh the cross-check.
