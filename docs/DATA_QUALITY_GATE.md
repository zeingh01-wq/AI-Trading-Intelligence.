# Market feed consistency gate

The Dukascopy cross-feed research job computes the median absolute close-price difference on exact common UTC candle-open timestamps. The default research threshold is 0.1% of the GetData close.

- At or below the threshold: `PASS`; cross-feed comparison/pooling is permitted for further validation, not automatically considered equivalent.
- Above the threshold: `MISMATCH_DO_NOT_MERGE`; cross-feed pooling is blocked. Each feed can still be researched independently, with separate results and execution assumptions.

The gate is implemented in `trading_intelligence/data_quality.py` and is covered by unit tests for pass, fail, boundary, and invalid inputs. It does not certify either source as broker-accurate, nor does it establish a trading edge.


## Observed time-gap diagnostics

The cross-feed report also records elapsed-time gaps for each M5 feed separately. It groups observed gaps into duration buckets, records UTC weekday boundaries and the largest intervals, and estimates missing bars only when the elapsed duration is an exact multiple of the requested timeframe.

These are descriptive diagnostics, **not** a market-session validator. Gold trading has scheduled closures and session breaks, and their UTC timing can vary with daylight-saving conventions and provider definitions. Until a verified session calendar is supplied and its timezone rules are documented, the report must not classify all elapsed intervals as missing tradable bars or data outages. The diagnostic intentionally avoids that assumption.

The implementation is `summarize_observed_time_gaps` in `trading_intelligence/data_quality.py`. Unit tests cover duration buckets, exact and irregular intervals, invalid ordering, and invalid timeframe input.
