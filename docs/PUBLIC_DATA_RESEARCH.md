# Public XAUUSD sample research run

The repository includes an optional GitHub Actions workflow that downloads a public evaluation sample at runtime, builds higher timeframes from M5, evaluates the causal multi-timeframe rules, and uploads the reports as a 30-day artifact.

## Data source and attribution

- Source project: GetData, [XAUUSD 5m OHLCV Metals Historical Data](https://github.com/getdata-finance/xauusd-5m-ohlcv-metals-historical-data)
- Raw sample: [XAUUSD_5m.csv](https://raw.githubusercontent.com/getdata-finance/xauusd-5m-ohlcv-metals-historical-data/main/XAUUSD_5m.csv)
- License declared by the source repository: MIT. Attribution: GetData.
- Schema: `datetime,open,high,low,close,volume`; timestamps are UTC candle-open ISO-8601; volume is tick volume.
- The source README describes the public GitHub sample as 35,954 M5 rows spanning 2026-03-26 through 2026-09-25. It is an evaluation sample, not the provider's full history.
- The raw sample is downloaded during the workflow and is not committed or redistributed in this repository. Its SHA-256 is recorded in the report.

## Reproducible workflow

GitHub Actions runs on relevant pushes, weekly on Sunday, or manually through the Actions tab (`XAUUSD public-sample research` → `Run workflow`). The workflow:
1. Downloads the raw sample.
2. Validates the XAUUSD CSV and timestamp metadata.
3. Resamples M5 into complete contiguous M15, H1, and H4 bars.
4. Runs the causal H4/H1 trend, M15 breakout, and M5 trigger rules.
5. Runs three cost sensitivity cases (low/base/high assumptions).
6. Uploads `research_summary.json`, `decisions.json`, trade CSVs, and equity curves as an artifact.

## Interpretation limits

This dataset is not necessarily the same as a user's broker feed. The public sample covers a limited window; the higher timeframes are resampled from M5, not independently sourced. Session closures can appear as mechanical gaps. Cost cases are illustrative assumptions, not verified broker quotes. The simulator omits contract size, tick value, margin, leverage, financing, variable spread, partial fills, and market impact. Results are preliminary research only and do not establish a profitable trading edge. A matched-window audit against Dukascopy bid history found large time-varying price-level differences; do not pool this GetData sample with Dukascopy data until the source/contract/price-side discrepancy is resolved.
