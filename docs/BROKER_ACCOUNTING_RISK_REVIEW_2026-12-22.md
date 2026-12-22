# Broker Accounting and Risk Review — 2026-12-22

## Scope

Static review of:
- `trading_intelligence/position_sizing.py`
- `trading_intelligence/broker_backtest.py`
- `trading_intelligence/multi_timeframe_backtest.py`
- `trading_intelligence/backtest.py`
- `trading_intelligence/metrics.py`
- `tests/test_broker_backtest.py`
- `tests/test_position_sizing.py`
- `tests/test_multi_timeframe_backtest.py`

This is a code-path review, not proof of correctness for every market condition, broker, account currency, or instrument configuration.

## Verified accounting behavior

1. The broker-specific simulator requires an explicit `ContractSpec`; it does not silently insert tick/lot defaults.
2. Entry and exit fills apply half-spread plus slippage in the adverse direction.
3. The sizing helper budgets stop distance plus estimated round-trip spread, slippage, and commission, then rounds lot size down to the configured lot step.
4. Entry commission is deducted when the position opens. Exit commission is deducted when it closes. Trade PnL includes both commissions; realized cash receives gross PnL less exit commission because entry commission was already deducted.
5. Open-position equity is marked using an adverse liquidation-side fill and estimated exit commission. Remaining positions are liquidated at the final available close.
6. The generic multi-timeframe simulator uses a cash/notional cap in addition to its stop-risk cap. The broker-specific simulator does not have an equivalent account-currency notional or margin cap.

## Material limitations

### 1. Margin and affordability are not modeled

`ContractSpec` contains contract size, tick size/value, and lot constraints, but no margin rate, leverage, account-currency conversion, or margin-call/stop-out rules. `run_broker_spec_backtest` sizes from stop-risk budget and broker maximum lots only. Therefore it can open a notional exposure that is larger than the account's cash-equivalent buying power.

This is not a broker-calibrated or fully-funded no-leverage simulation. Do not use its equity curve as evidence that a position is affordable on Exness or any other broker. A correct implementation needs verified account currency, symbol contract/tick-value conversion, margin rules, and relevant account settings. These are not currently established.

### 2. Trade return percentage has a different denominator

The broker-specific simulator sets `Trade.return_pct = net_pnl / risk_budget * 100`, while the generic simulators use a cost/notional-based denominator. In the broker-specific path this field is effectively return on allocated stop-risk budget (a percentage of the risk budget), not return on position notional. Consumers must not compare this field across simulator types without normalizing its definition. Trade PnL and the equity curve remain the primary comparable accounting outputs within the broker-specific run.

### 3. Tick-value conversion is an external assumption

The sizing helper assumes `tick_value_per_lot` is already expressed in the account currency per tick per lot. If the broker quotes tick value in another currency, or it changes with conversion rates, the supplied value must be converted correctly by the caller. The current code does not retrieve or validate that conversion.

### 4. OHLC execution remains approximate

Stop/target ordering is conservative when both levels are inside one candle, but OHLC bars do not reveal the actual intrabar path, bid/ask spread changes, queueing, latency, partial fills, or broker rejection. Fixed spread/slippage inputs are scenarios, not historical execution records.

## Test status

The latest observed GitHub Actions Python Tests run was **50964008972**, completed successfully. Its single test job and the listed unit-test and CLI-help steps all concluded successfully. This run was on commit `ca5682e49a595d4ce29e8ced6a50006d74058546`.

Existing tests cover explicit contract specification, tick-value effect on lot sizing, execution costs, timestamps, lot-step rounding, risk-budget limits, and selected fill/exit cases. They do not establish margin affordability, account-currency conversion, or comparability of `Trade.return_pct` across simulator implementations.

## Decision

- No accounting change is made in this review because a safe margin/notional implementation requires verified broker and account inputs that are not available.
- Keep broker-specific simulation marked **research-only / not broker-calibrated**.
- Do not use this simulator to authorize paper or live execution.
- Before broker-calibrated testing, add explicit margin/account-currency inputs, tests for affordability and margin constraints, and a single documented definition for trade return metrics.
- Do not open the reserved XAUUSD holdout and do not alter strategy parameters based on these findings.
