# Heikin Ashi Pure Zone Research Protocol

Status: specification only. No performance claim and no strategy approval.

## Objective
Identify which Heikin Ashi Pure candle zones succeed or fail, explain the shared characteristics, and test whether adding independently defined context (market structure, volatility, activity/volume proxies, and higher-timeframe direction) improves out-of-sample outcomes. The unit of analysis is a zone, not an isolated candle.

## Freeze the definitions before testing

### Heikin Ashi candles
For each completed standard OHLC bar:
- HA close = (O + H + L + C) / 4
- HA open = (previous HA open + previous HA close) / 2; initialize the first bar using (O + C) / 2.
- HA high = max(H, HA open, HA close)
- HA low = min(L, HA open, HA close)

Use the underlying market OHLC for fills, stops, targets, and PnL. Heikin Ashi prices are synthetic and must never be treated as executable prices.

### Pure candle
- Bearish Pure: HA close < HA open and upper wick is zero within a predeclared numerical tolerance.
- Bullish Pure: HA close > HA open and lower wick is zero within the same tolerance.
- Also record wick size in ticks and as a fraction of candle range; run exact-zero and small-wick tolerance variants separately. Do not silently change the definition after seeing results.
- A doji or zero-range candle is not Pure.

### Zone construction
Create separate, predeclared zone variants:
1. Single-candle zone: the underlying-price interval spanning the real candle body (open to close) of the first qualifying Pure candle.
2. Two-candle zone: the union of the real bodies of the first two consecutive same-direction Pure candles.
3. Full-range sensitivity: repeat using underlying high-low ranges, but report separately; do not mix with body zones.

Record both the zone bounds and the source candle timestamps. If the user's intended zone is later clarified, add it as a new variant rather than rewriting old results.

## What counts as a zone outcome
A zone becomes eligible only after its defining candle(s) close. Evaluate subsequent market-price bars only.
- First retest: first later touch of the zone after price has moved away by a predeclared minimum distance (in ticks and ATR units).
- Success: after the first retest, price reaches a fixed favorable excursion (for example 1R) before the invalidation/stop level, within a fixed maximum horizon.
- Failure: invalidation/stop is reached first.
- Neither reached: unresolved/expired, reported separately (not counted as a win or loss).
- Ambiguous same-bar stop/target ordering: use lower-timeframe data if available; otherwise apply the conservative stop-first rule.
- Deduplicate overlapping zones and prevent one price move from being counted repeatedly as many independent wins. Report both raw and clustered counts.

The 1R, stop placement, retest distance, expiry horizon, and costs must be fixed before the evaluation. Test a small pre-registered sensitivity grid on development data only.

## Explain success and failure
For every zone, store a row with:
- instrument, feed, timeframe, timestamps, direction, zone bounds/width;
- Pure candle count, body/range ratio, total range, wick ticks, consecutive-candle properties;
- ATR/volatility percentile, trend and market structure known at zone creation;
- distance to prior swing highs/lows, session and time-of-day;
- tick-volume percentile and volume-profile/activity proxy, explicitly not true centralized volume or order-book liquidity;
- higher-timeframe direction and alignment, calculated using completed bars only;
- retest delay, number of retests, penetration depth, approach speed, maximum favorable/adverse excursion;
- outcome, R multiple, fees, spread, slippage, and reason for invalidation.

Compare successful, failed, and unresolved zones using effect sizes and confidence intervals, not anecdotes. Analyze features individually and jointly. Check whether any apparent factor remains useful across instruments, timeframes, sessions, and volatility regimes. Use grouped/clustered statistical uncertainty because zones from the same market episode are not independent.

## Candidate context combinations
Test each separately against the Pure-only baseline:
- higher-timeframe trend alignment;
- swing structure / break of structure;
- distance to prior liquidity pools (price-defined highs/lows, not claimed order flow);
- volatility regime and ATR-normalized zone width;
- tick-volume/activity percentile;
- session/time-of-day;
- heatmap or volume-profile proxy, only when the source and construction are documented.

Only then test combinations. Do not assume more filters are better; measure whether they improve net expectancy and robustness without destroying sample size.

## Data and validation safeguards
- Keep each market-data provider separate until timestamps and price construction pass a documented consistency audit.
- Use a sufficiently long history spanning multiple regimes; retain provenance and checksums.
- Split chronologically into development, validation, and a final untouched holdout. The holdout is opened once after definitions, parameters, costs, and candidate selection are frozen.
- Use walk-forward folds within development/validation. No random shuffling, future candle access, or feature computation using future information.
- Account for spread, commission, slippage, gaps, and instrument-specific contract/tick values. Do not guess broker specifications.
- Report sample size, trade/zone counts, win rate, expectancy, profit factor, drawdown, R distribution, confidence intervals, fold-by-fold results, and adverse-cost stress tests.
- Compare against Pure-only, context-only, simple directional baselines, and no-trade.
- Correct for multiple comparisons / feature mining; a pattern discovered among many features is exploratory until independently confirmed.

## Decision standard
A zone characteristic is a candidate explanation only if it is available at zone creation or retest time, has a plausible effect size, sufficient sample support, and repeats in later unseen data and independent feeds. A successful historical zone does not prove that the feature caused success. No candidate is live-approved by this research. The existing project remains offline research software.
