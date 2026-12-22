# Return Metric Contract V1

**Status:** DOCUMENTED_CONTRACT / LEGACY_FIELDS_UNCHANGED / RESEARCH_ONLY  
**Date:** 2026-12-22

## Purpose

The project currently has multiple backtest engines with different trade-level
return denominators. A field named `return_pct` must not be compared across
engines unless its denominator and accounting basis are identical.

This document freezes the interpretation of the current fields. It does not
change strategy rules, historical results, cost assumptions, or the reserved
final holdout.

## Existing field semantics

| Field | Current meaning | Comparable across engines? |
|---|---|---|
| `BacktestResult.total_return_pct` | `(final_equity / initial_cash_or_equity - 1) * 100` | Only when both engines use the same account currency, equity marking, open-position treatment, and complete cost model. |
| Generic `Trade.return_pct` | Trade net PnL divided by the position's entry cost, multiplied by 100. | No. It is a position-cost return, not return on account equity or planned risk. |
| Broker-spec `Trade.return_pct` | Trade net PnL divided by the sizing function's planned risk budget, multiplied by 100. | No. It is a planned-risk-budget return, not return on notional or account equity. |
| `metrics.expectancy_per_trade` | Arithmetic mean of closed-trade PnL in the simulator's account-currency units. | Only if account currency and PnL conversion conventions match. |
| `metrics.sharpe_ratio_annualized` | Sharpe computed from successive equity-curve observations and a caller-supplied annualization assumption. | Only when observation frequency and annualization assumptions match. |

## Canonical reporting contract for future work

Every published experiment must report these separately:

1. **Portfolio net return (%)**: change in account equity divided by initial
   account equity. State whether open positions are liquidated or marked to
   market at the endpoint.
2. **Trade net PnL (account currency)**: realized PnL after all modeled
   entry/exit costs and financing charges. State the account currency.
3. **Return on planned risk (%)**: trade net PnL divided by the planned
   account-currency risk budget recorded at entry. The risk budget must be
   stored per trade; it must not be reconstructed from current equity later.
4. **Return on notional (%)**: trade net PnL divided by entry notional expressed
   in the same account currency. This requires a valid contract multiplier
   and currency conversion at the specified valuation time.
5. **Drawdown (%)**: peak-to-trough decline from the consistently marked
   account-equity curve.
6. **Trading costs**: spread, slippage, commission, swap/financing, and any
   conversion fees reported separately where data permits.

A metric must be marked unavailable rather than estimated from an incompatible
denominator or missing currency conversion.

## Accounting constraints discovered in code review

- The generic engine computes each closed trade's `return_pct` as net PnL
  divided by entry cost.
- The broker-spec engine computes each closed trade's `return_pct` as net PnL
  divided by the sizing function's planned risk budget.
- Both engines compute the result-level portfolio return from final equity
  divided by initial capital. This result-level percentage is conceptually
  distinct from the trade-level percentage.
- The broker sizing function expects tick value in account currency per tick
  per lot. Its risk budget is equity multiplied by `risk_fraction`; its
  estimated stop risk includes modeled execution costs.
- The current broker simulator does not yet model actual margin affordability,
  dynamic high-margin requirements, margin calls, stop-out, overnight swap
  accrual, or a verified historical Exness spread series.
- The broker simulator's current cash/equity treatment must not be described
  as a complete Exness account ledger.

## Migration rules

- Do not silently rename or reinterpret legacy `return_pct` fields.
- Any future schema migration must add explicit named fields, preserve old
  fields temporarily for compatibility, and include regression tests covering
  long and short trades, costs, partial/zero risk budgets, and equity changes.
- Portfolio return, trade return on risk, and trade return on notional must
  never share an ambiguous field name.
- Cross-engine comparisons must use portfolio-level metrics on aligned
  account-currency equity curves, or explicitly labeled trade-level metrics
  with identical denominators.
- Historical results already published remain unchanged and must be labeled
  with their original metric semantics.

## Validation and holdout policy

This contract is a reporting safeguard, not evidence of a profitable edge.
The development results remain negative for the tested baseline and coded
proxies. The final holdout remains reserved and unevaluated. No candidate is
approved for paper or live execution by this document.

## Decision

Keep the current code and historical outputs unchanged for this step. Adopt
this contract before introducing new return fields or broker-accounting logic.
