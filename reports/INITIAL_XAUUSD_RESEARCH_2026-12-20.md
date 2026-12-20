# Initial XAUUSD public-sample research report — 2026-12-20

## Executive result

**Data caveat:** This initial MTF run used the GetData public sample. A later cross-feed audit found large, time-varying price-level discrepancies versus Dukascopy bid history. This report is specific to the GetData sample and should not be pooled with Dukascopy results. See `DUKASCOPY_CROSSCHECK_2026-12-20.md`.



**The first H4/H1/M15/M5 baseline did not establish a positive trading edge.** Its full-sample return changes from slightly positive under an optimistic cost case to negative under the base and high cost cases. The frozen walk-forward evaluation is also negative on average and contains very few trades. Do not deploy this rule set.

## Data and provenance

- Source: [GetData XAUUSD 5m OHLCV sample](https://github.com/getdata-finance/xauusd-5m-ohlcv-metals-historical-data)
- License declared by source repository: MIT; attribution: GetData.
- SHA-256: `acb0d2f86b030a3ead93d92038ea27c21db6f5171acfec7a7c316faf90a9e3db`
- 35,954 M5 candles, from `2026-03-26T02:30:00+00:00` through `2026-09-25T20:40:00+00:00`.
- Derived complete contiguous bars: 11,978 M15; 2,974 H1; 651 H4.
- Volume field is tick volume, not exchange-traded volume.
- This is a limited evaluation sample, not full historical coverage and not necessarily the user's broker feed.

The mechanical M5 gap scan reports 136 intervals and 16,969 missing expected bars. This count includes market closures/session breaks; it is not a verified count of bad data.

## Rule set tested

- H4/H1: 10/30 SMA directional alignment.
- M15: 20-bar prior-range close breakout.
- M5: fresh 5/13 SMA crossover.
- BUY/SELL only when all four layers agree; otherwise WAIT.
- Decisions use completed candles only; execution is next M5 open.
- Initial equity: USD 10,000; risk fraction 1%; stop 0.5%; target 1%.
- The simulator includes fee, spread, and slippage assumptions, but not broker contract sizing, tick value, swap, leverage, margin, or market impact.

## Full-sample cost sensitivity

| Scenario | Fee per side | Spread | Slippage per side | Final equity | Return | Max drawdown | Trades | Win rate | Profit factor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Low cost | 0.02% | 1 bp | 0.5 bp | $10,015.83 | +0.158% | 3.339% | 16 | 37.5% | 1.028 |
| Base cost | 0.05% | 2 bp | 1 bp | $9,904.33 | -0.957% | 3.812% | 16 | 37.5% | 0.846 |
| High cost | 0.10% | 5 bp | 2 bp | $9,708.24 | -2.918% | 4.652% | 16 | 37.5% | 0.606 |

Buy-and-hold price return over the sample was -7.109%, before any trading costs. It is a simple price benchmark, not a tradable broker-equivalent comparison.

## Frozen walk-forward result (base cost)

- Warmup: 8,000 M5 bars.
- Test windows: 5 chronological, non-overlapping folds of 5,000 M5 bars each.
- Parameters were frozen; no optimization was performed.
- Each fold starts flat; the last warmup signal is not carried into test.
- Mean test return: **-0.217%**.
- Median test return: **-0.367%**.
- Positive folds: **1 of 5**.
- Closed trades across folds: **9**.
- Mean fold maximum drawdown: **1.083%**.

The fold trade count is too small for a reliable statistical conclusion. One positive fold does not establish an edge.

| Fold | Test period (UTC) | Trades | Return | Max drawdown | Profit factor |
|---:|---|---:|---:|---:|---:|
| 1 | 2026-05-07 to 2026-06-02 | 3 | +1.137% | 1.245% | 2.818 |
| 2 | 2026-06-02 to 2026-06-26 | 3 | -0.367% | 2.076% | 0.703 |
| 3 | 2026-06-26 to 2026-07-22 | 1 | -0.620% | 0.620% | 0.000 |
| 4 | 2026-07-22 to 2026-08-18 | 2 | -1.235% | 1.473% | 0.000 |
| 5 | 2026-08-18 to 2026-09-11 | 0 | 0.000% | 0.000% | 0.000 |

## Decision

**Research baseline only — not approved for live use.**

This version is a useful end-to-end engineering test, not a final trading brain. The current result is insufficient to recommend the strategy. Do not connect it to a live account.

## Next research gates

1. Audit session gaps and compare the public sample with a second independent source.
2. Implement and test the documented trading-school families as independent hypotheses.
3. Add stronger chronological out-of-sample tests and reserve a final untouched holdout.
4. Calibrate spread, commission, tick value, contract size, and financing to the exact broker specification.
5. Only consider paper trading after independent hypotheses show repeatable net results across regimes and data sources.
