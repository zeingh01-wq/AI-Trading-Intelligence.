# Market feed consistency gate

The Dukascopy cross-feed research job computes the median absolute close-price difference on exact common UTC candle-open timestamps. The default research threshold is 0.1% of the GetData close.

- At or below the threshold: `PASS`; cross-feed comparison/pooling is permitted for further validation, not automatically considered equivalent.
- Above the threshold: `MISMATCH_DO_NOT_MERGE`; cross-feed pooling is blocked. Each feed can still be researched independently, with separate results and execution assumptions.

The gate is implemented in `trading_intelligence/data_quality.py` and is covered by unit tests for pass, fail, boundary, and invalid inputs. It does not certify either source as broker-accurate, nor does it establish a trading edge.
