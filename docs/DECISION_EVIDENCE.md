# Decision evidence and reason codes

The current XAUUSD baseline emits BUY, SELL, or WAIT at each completed M5 close. Its four independent components are:

1. H4 trend context.
2. H1 trend context.
3. M15 confirmed prior-window breakout.
4. M5 fresh moving-average crossover trigger.

BUY or SELL requires all four components to agree in the same direction. Otherwise the engine returns WAIT.

## Explainability fields

Each decision includes:

- `reason`: concise human-readable summary.
- `reason_codes`: stable machine-readable reason identifiers.
- `context`: each timeframe's direction, local reason, and number of completed candles visible at decision time.
- `evidence.bullish_votes`, `bearish_votes`, and `neutral_votes`: counts across the four components.
- `evidence.strongest_directional_alignment`: maximum same-direction vote count, from zero to four.

The vote count is **not** a probability, calibrated confidence, or estimate of profitability. No probability is displayed because no calibration study has been completed.

## Current reason codes

- `BULLISH_FULL_ALIGNMENT`: H4/H1/M15/M5 all bullish.
- `BEARISH_FULL_ALIGNMENT`: H4/H1/M15/M5 all bearish.
- `WAIT_INSUFFICIENT_HISTORY`: one or more components lacks the required completed history.
- `WAIT_HIGHER_TIMEFRAME_CONFLICT`: H4 and H1 disagree directionally.
- `WAIT_NO_M15_BREAKOUT`: no confirmed M15 breakout is present.
- `WAIT_NO_M5_TRIGGER`: no fresh M5 crossover trigger is present.
- `WAIT_PARTIAL_ALIGNMENT`: data exists, but the four components do not fully agree for another reason.

More than one WAIT reason code can be present at once.

## Safety and validation

The engine uses only completed H4/H1/M15 candles at each M5 decision timestamp. Its no-lookahead test changes unclosed higher-timeframe candle values and verifies the earlier decision is unchanged. A BUY/SELL decision is still a research hypothesis, not an instruction to place an order. Any simulator must execute no earlier than the next M5 open and model costs.

The current four-component rule has not demonstrated a robust positive out-of-sample edge. The evidence fields are for auditability, not signal marketing. Do not promote or combine strategies until walk-forward, cross-feed, cost, and regime tests support them.
