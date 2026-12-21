# Exness Standard — XAUUSD profile and verification gate

The selected target account for this research project is **Exness Standard**. This document records only published instrument/account facts and separates them from settings that must be read from the user's own MT4/MT5 symbol specification or historical quotes.

## Published facts

Verified against Exness official pages on 20 December 2026:

- XAUUSD is available on Standard accounts.
- Contract size: 100 troy ounces per lot.
- Published pip size: 0.01.
- Minimum trading volume: 0.01 lot.
- Maximum XAUUSD volume: 200 lots (subject to the instrument's trading conditions).
- Standard account commission: none.
- Standard account execution: market execution.
- Standard account spread is variable; Exness advertises account spreads from 0.2 pips generally. This is not an XAUUSD historical spread assumption and must not be used as one.
- Swap may apply; Exness describes triple swap on Wednesday for XAUUSD, with schedules potentially changing around holidays.

Official references:
- https://get.exness.help/hc/en-us/articles/17854173039388-Commodities
- https://get.exness.help/hc/en-us/articles/17537782738460-Standard-account
- https://get.exness.help/hc/en-us/articles/360014740179-Common-trading-terms

## Must be verified from the user's own trading platform/account

Do not silently infer these values from the public summary:

1. Account currency (for example USD or EGP).
2. MT4/MT5 symbol name and full XAUUSD contract specification.
3. Tick size / minimum price change and tick value per lot in the account currency.
4. Volume step (lot step), and any account-specific maximum volume.
5. Actual bid/ask spread history for the periods being backtested.
6. Swap long/short values and the exact rollover schedule.
7. Current margin requirements and any dynamic/high-margin windows.

The public Exness page reports a pip size of 0.01; the project does not automatically equate that to the platform's tick-size field. Likewise, tick value must be expressed in the account currency before the broker-aware simulator can safely use it. If the account is denominated in EGP, currency conversion must be modeled from historical conversion data; do not enter a USD tick value as though it were EGP.

## Backtest policy

- Commission defaults to zero for the selected Standard account based on Exness's published Standard terms; verify account-specific terms and override only if they differ.
- The `analyze-xauusd` CLI defaults `--fee` to `0.0` for this account profile; enter an explicit non-zero value only if the account terms differ. Historical development scripts and hypothesis screening must also use `fee_rate=0.0`. Earlier runs using `fee_rate=0.0005` charged a synthetic 0.05% notional fee on each side and are not valid Exness Standard results; retain them only as historical diagnostics, not as broker-calibrated evidence.
- The broker CLI now requires explicit spread and slippage assumptions; no default spread is silently inserted. A fixed spread-bps input is a sensitivity scenario only, not an exact historical Exness spread series. Use time-aligned historical bid/ask data before calling a run broker-calibrated.
- Slippage must be stressed rather than assumed to be zero.
- Swaps are currently not modeled by the broker-spec simulator. Avoid claiming overnight PnL is fully broker-accurate until financing is added.
- The engine remains research-only. No Exness login, account connection, or live order placement is implemented or authorized.

## Readiness

The account type is selected, but a fully broker-calibrated run is **blocked** until the platform-specific tick value, tick size, lot step, account currency, and appropriate historical spread assumptions are verified. The broker CLI now forces spread and slippage assumptions to be entered explicitly rather than silently using generic defaults. The published contract size, pip size, minimum lot, maximum volume, and zero-commission account rule are not a substitute for those missing fields.
