# Hypothetical Margin Scenarios V1

**Status:** RESEARCH_ONLY / SCENARIO_ARITHMETIC_ONLY / NOT_BROKER_CALIBRATED

## Purpose

The research simulator needs a transparent way to reject positions that would
not fit a stated fixed-leverage margin scenario. This is a simple arithmetic
check, not an implementation of Exness or any other broker's margin engine.

## Formula

For explicitly supplied account-currency notional per lot:

`required_margin = notional_per_lot_account_ccy * lots / leverage`

`available_margin = max(0, equity - used_margin)`

A scenario is affordable only when required margin does not exceed available
margin. Inputs must be supplied by the caller; no broker defaults are embedded.

## Deliberate limitations

- No dynamic high-margin requirements or event-based leverage changes.
- No maintenance margin, margin call, stop-out, liquidation order, or gap-risk
  simulation.
- No currency conversion. Notional must already be expressed in account
  currency at the chosen valuation time.
- No claim that public leverage limits are continuously available to a given
  account, instrument, volume, or time.
- No link to a broker account and no live order capability.

## Validation

Unit tests cover fixed-leverage arithmetic, existing used margin, insufficient
available margin, invalid values, and non-finite inputs.

## Decision

Use this helper only to compare clearly labeled hypothetical scenarios.
Do not use its output as proof of Exness affordability or live readiness.
The final holdout remains reserved and unevaluated; no strategy is approved.
