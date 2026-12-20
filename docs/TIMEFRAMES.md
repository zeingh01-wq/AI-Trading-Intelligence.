# Timeframe and market-data quality utilities

`inspect_candle_gaps(candles, timeframe)` reports timestamp intervals that do not match the expected bar cadence. It intentionally does not label every gap as corrupt: gold market closures, weekends, holidays, and broker session breaks must be distinguished from missing vendor data.

`resample_candles(candles, source_timeframe, target_timeframe)` aggregates complete UTC-aligned buckets only. OHLC uses first open, maximum high, minimum low, and final close; volume is summed. Incomplete buckets and buckets with missing source bars are discarded rather than silently fabricated.

For an XAUUSD workflow, preserve vendor timestamps and timezone metadata, establish whether timestamps denote candle-open or candle-close time, and document the broker's daily rollover/session conventions before resampling. UTC alignment alone does not make different broker feeds interchangeable. Use real provider data for research; sample CSV remains a software fixture.
