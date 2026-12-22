# Exness Standard XAUUSD Specification Audit — 2026-12-22

## Purpose and boundary

This document records public Exness instrument/account facts relevant to the research simulator. It does not assert that the user's specific account has been inspected. It does not authorize paper or live trading. Public specifications are not a substitute for the exact symbol specification shown in the user's MT4/MT5 terminal or Personal Area.

## Publicly documented facts

Sources reviewed on 2026-12-22:

1. Exness Help Center — Commodities:
   https://get.exness.help/hc/ar/articles/17854173039388-%D8%B3%D9%84%D8%B9
   For XAUUSD, the page lists supported account types including Standard, contract size 100 troy ounces, pip size 0.01, minimum volume 0.01 lot, maximum volume 200 lots, and leverage up to unlimited if eligible. It also lists higher-margin-requirement ranges of 1:200–1:1000 and triple Wednesday swap (subject to holiday schedule changes).
2. Exness Help Center — Standard account:
   https://get.exness.help/hc/en-us/articles/17537782738460-Standard-account
   Standard is market execution, no trading commission, spread from 0.2 pips (not a guaranteed XAUUSD live spread), minimum volume 0.01 lot, margin call 60%, and published maximum lot limits vary by time/instrument.
3. Exness Help Center — Higher Margin Requirements:
   https://get.exness.help/hc/ar/articles/20618327917596-%D9%85%D8%AA%D8%B7%D9%84%D8%A8%D8%A7%D8%AA-%D8%A7%D9%84%D9%87%D8%A7%D9%85%D8%B4-%D8%A7%D9%84%D9%85%D8%B1%D8%AA%D9%81%D8%B9
   The page lists XAUUSD HMR leverage ranges of 1:200–1:1000 (0.1%–0.5%). Actual application depends on the relevant instrument/time/event/account conditions; it must not be hardcoded as one universal margin rate.
4. Exness Help Center — Trading Calculator:
   https://get.exness.help/hc/en-us/articles/18043874767772-Trading-calculator
   Calculator outputs depend on account type, account currency, instrument, volume, leverage and current market data. Spread cost is variable; pip value and margin are expressed in account currency.
5. Exness Help Center — Tick history:
   https://www.exness.com/tick-history/
   Exness describes historical bid/ask tick data as indicative. It distinguishes Standard account symbols with the m suffix (example XAUUSDm), Cent with c, and Pro without suffix (some Zero symbols may also have no suffix).
6. Exness Help Center — Margin:
   https://get.exness.help/hc/en-us/articles/360014504992-Margin
   Margin calculation may be dynamic or fixed by instrument and conditions. The XAUUSD247 instrument is explicitly documented with fixed margin requirements; do not assume its treatment applies identically to ordinary XAUUSD.

## Facts safe to encode as reference defaults (not user-account calibration)

- Candidate symbol to verify: XAUUSDm for Standard accounts (suffix can vary by platform/account context; user must confirm exact symbol).
- Contract size: 100 troy ounces per lot.
- Displayed pip size: 0.01.
- Minimum volume: 0.01 lot.
- Standard commission: no trading commission on the Standard account.
- Execution: market execution.
- Spread: variable; the account page's "from" spread is not an historical XAUUSD cost series.
- Swap: can apply; the commodity page documents triple Wednesday swap for XAUUSD, subject to schedule changes.
- Margin: leverage can be conditional; HMR ranges are published for XAUUSD and can change the effective requirement.
- Standard account page publishes a 60% margin-call level. Its stop-out information is account-level and must be checked in the user's actual account/terminal before modelling it.

These facts can be used as a checklist/reference, not as a complete executable ContractSpec.

## Critical missing account-specific inputs

Do not guess or silently default any of these:

1. Account currency (USD, EGP, or another currency).
2. Exact terminal symbol name, including suffix.
3. Tick size (price increment) and tick value per lot in the account currency.
4. Lot step, min/max volume and current instrument-specific trading limits.
5. Live/effective leverage and XAUUSD margin rate, including HMR schedules.
6. Stop-out calculation and margin-call/stop-out behavior for this exact account entity.
7. Historical bid/ask or time-aligned spread series for XAUUSDm.
8. Long/short swap rates and the applicable rollover calendar.
9. Currency conversion method/rates for PnL, tick value and margin if the account currency is not USD.

## Simulator decision

No broker-specific margin or tick-value patch is made from public facts alone. The current `ContractSpec` requires an explicit tick value in account currency; public contract size and pip size do not uniquely determine it without account currency and conversion details. The current broker backtest also lacks margin affordability, dynamic HMR, swap accrual, and broker stop-out simulation.

Status remains: PUBLIC_SPEC_REFERENCE_ONLY / RESEARCH_ONLY / NOT_EXNESS_CALIBRATED.

## Required next validation

Before implementing a broker-calibrated simulator, obtain the following values from the user's MT4/MT5 symbol specification or Exness calculator for the exact Standard account and XAUUSD symbol: account currency, tick size, tick value per lot, lot step, minimum lot, contract size, margin rate/leverage, and a sample long/short swap quote. Then add unit tests for account-currency PnL conversion, lot-step rounding, margin affordability, HMR transitions, swap accrual and stop-out. Do not ask for passwords, API keys, or account login credentials.
