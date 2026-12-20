# Market feed consistency gate

The Dukascopy cross-feed research job computes the median absolute close-price difference on exact common UTC candle-open timestamps. The default research threshold is 0.1% of the GetData close.

- At or below the threshold: `PASS`; cross-feed comparison/pooling is permitted for further validation, not automatically considered equivalent.
- Above the threshold: `MISMATCH_DO_NOT_MERGE`; cross-feed pooling is blocked. Each feed can still be researched independently, with separate results and execution assumptions.

The gate is implemented in `trading_intelligence/data_quality.py` and is covered by unit tests for pass, fail, boundary, and invalid inputs. It does not certify either source as broker-accurate, nor does it establish a trading edge.


## Observed time-gap diagnostics

The cross-feed report also records elapsed-time gaps for each M5 feed separately. It groups observed gaps into duration buckets, records UTC weekday boundaries and the largest intervals, and estimates missing bars only when the elapsed duration is an exact multiple of the requested timeframe.

These are descriptive diagnostics, **not** a market-session validator. Gold trading has scheduled closures and session breaks, and their UTC timing can vary with daylight-saving conventions and provider definitions. Until a verified session calendar is supplied and its timezone rules are documented, the report must not classify all elapsed intervals as missing tradable bars or data outages. The diagnostic intentionally avoids that assumption.

The implementation is `summarize_observed_time_gaps` in `trading_intelligence/data_quality.py`. Unit tests cover duration buckets, exact and irregular intervals, invalid ordering, and invalid timeframe input.


## Explicit UTC session-calendar classifier

A second-stage classifier is available as `classify_gaps_with_session_calendar`. It counts expected candle-open timestamps that fall inside caller-supplied weekly UTC trading windows, then subtracts explicit holiday dates and exceptional closed intervals. A gap is labelled `SESSION_CLOSURE_CONSISTENT` only when no expected open candle falls inside it; otherwise it is labelled `POSSIBLE_DATA_GAP`. This is a data-quality flag, not proof that a provider failed to publish a candle.

The calendar must identify its source and declare UTC explicitly. Weekly windows use weekday numbers (Monday=0 through Sunday=6), integer minutes since midnight, start-inclusive/end-exclusive; windows crossing midnight must be split. Seasonal schedules must be supplied as separate profiles with explicit validity dates. Do not mix summer and winter windows in one profile, and do not apply an Exness schedule to Dukascopy data.

### Published Dukascopy XAU/USD schedule reference

Dukascopy publishes the following daily break in GMT:
- Summer schedule: 21:00–22:00.
- Winter schedule: 22:00–23:00.
- It also notes a special 17:00–21:00 unavailability on US national holidays.

Source: https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/

The schedule page labels summer/winter but the classifier does not infer seasonal transition dates from the label. A researcher must supply date-bounded seasonal profiles and a holiday exception list verified for the exact feed/product and historical period. Until those are supplied, the cross-feed workflow reports descriptive elapsed-time gaps only and does not claim session-aware classification.

### Example weekly windows (illustrative configuration only)

For a provider-confirmed summer profile, a possible weekly shape is Sunday open from 21:00 UTC, Monday–Thursday open except 21:00–22:00 UTC, Friday close at 21:00 UTC, and Saturday closed. The corresponding winter profile shifts those boundaries one hour later. These are configuration examples, not an applied calendar for the current downloaded sample. Confirm the applicable historical seasonal boundaries and holiday exceptions before use.

The unit tests cover daily breaks, open-session missing bars, weekend closure, explicit holiday dates, and invalid calendar definitions.


### Separate Exness reference

Exness provides an instrument-hours schedule that can be generated for a selected symbol, date range, and timezone, including known holidays and daylight-saving changes. It states that its trading servers use UTC+0 and notes that XAUUSD is usually closed during forex rollover. Source: https://get.exness.help/hc/en-us/articles/4405235684498-Instrument-trading-hours

This schedule is relevant only to a future Exness-specific execution dataset. It must not be used to classify Dukascopy public-feed timestamps.


### Date-bounded Dukascopy XAU/USD 2026 summer profile

A reference-only JSON profile is stored at `config/session_calendars/dukascopy_xauusd_2026_us_dst_profile.json`. It records the published summer daily break (21:00–22:00 UTC), Sunday weekly opening, Friday weekly close, and an explicit validity window ending when Dukascopy announced the 2026 bullion winter schedule would begin on 1 November 2026.

Dukascopy's 30 October 2026 notice explicitly says bullions move to the winter schedule on 1 November, while its regular trading-hours page publishes the XAU/USD summer/winter break times. Sources:
- https://www.dukascopy.com/swiss/english/home/
- https://www.dukascopy.com/swiss/english/forex/forex-trading-accounts/link/

The profile is intentionally marked `holiday_exceptions_status: NOT_COMPLETE`, `safe_to_classify_as_complete_calendar: false`, and `use_in_cross_feed_report: false`. Dukascopy's regular-hours page notes special US-holiday unavailability, and the official Trading Breaks Calendar provides date-specific exceptions but warns those schedules may change. Those exact exceptions have not yet been transcribed into this profile. Therefore it is a documented schedule reference, not an active complete calendar and not a basis for calling every flagged gap a missing-data event.

The classifier now requires `valid_from_utc` and `valid_to_utc`, and rejects candles outside the selected profile's date range. This prevents a summer profile from being applied silently to winter data. The profile is not applied to Exness data.
