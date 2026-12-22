# XAUUSD long-history run audit — 2026-12-21

## Run provenance

- GitHub Actions run: 50907218242
- Commit tested: 4f96e42524e42c7f671f74f0a3d34622cba2251b
- Workflow conclusion: success; all 10 research steps completed.
- Artifact: `xauusd-long-history-research` (artifact ID 17485146636; 18,428,462 bytes).
- Source: Dukascopy public XAUUSD bid M5, UTC, candle-open timestamps.
- Source file SHA-256: `209b8e58b9dfdefe6afd5a3d17044b1edd267827089166157e0ec6330f4e5958`.

## Dataset and reservation

- Total: 1,142,228 M5 bars.
- Development: 913,782 bars, 2010-01-01 through 2022-10-11 16:55 UTC.
- Reserved final segment: 228,446 bars, 2022-10-11 17:00 through 2025-12-31 21:55 UTC.
- Holdout status: `RESERVED_NOT_EVALUATED`. No performance result from this segment is reported.
- Mechanical feed check reports 4,054 gaps / 540,820 theoretical missing bars. This is not a confirmed defect count; session closures, weekends, DST and source conventions require calendar-aware validation.

## Frozen multi-timeframe baseline

Rule: H4/H1 SMA trend + M15 prior-range breakout + M5 fresh SMA crossover. Fixed parameters; no parameter search. Signals execute at next M5 open. Twenty non-overlapping development test folds.

| Cost scenario | Mean fold return | Median fold return | Positive folds | Closed trades | Mean fold max DD |
|---|---:|---:|---:|---:|---:|
| Base (2 bps spread + 1 bps slippage) | -0.354% | -0.370% | 8/20 | 251 | 3.003% |
| 1.5x (3 + 1.5 bps) | -0.629% | -0.535% | 8/20 | 251 | 3.066% |
| 2x (4 + 2 bps) | -0.829% | -1.171% | 6/20 | 251 | 3.123% |

The development-period descriptive baseline (not OOS) returned -11.156%, max drawdown 13.267%, 295 closed trades, and profit factor 0.887.

These fold means are descriptive fold statistics, not a compounded portfolio return. Fold trade counts are small and uneven; no edge is established.

## Independent 12-rule development screen

All 12 registered proxies were tested independently on development M5 only, under the same simplified risk/exit and three fixed cost scenarios. None achieved profit factor above 1.0 in the base scenario; all 12 had negative expectancy and negative total return. Base-scenario profit-factor range: 0.416–0.881. All remained below 1.0 in both stress scenarios.

The 12 names are:
- Wyckoff proxies: spring/upthrust, SOS/SOW, secondary test.
- SMC/ICT proxies: liquidity sweep, displacement/FVG, BOS/CHOCH.
- Volume/Profile proxies: VWAP reclaim, relative-volume breakout, POC proxy reversion.
- Quant proxies: SMA crossover, RSI reversion, breakout.

Important: this is a coarse M5 proxy screen, not full implementations of the user's complete 15-school library, not multi-timeframe tests for each school, and not chronological OOS validation. The negative results reject these current coded proxies under this model; they do not disprove the underlying schools or all possible implementations.

## Decision

- Profitability gate: `NOT_EVALUABLE`.
- Candidate approved: no.
- Paper/live trading authorized: no.
- Holdout remains closed.
- No strategy should be selected or tuned from this report alone.

## Required work before any confirmatory test

1. Audit the backtest mechanics and risk sizing, especially compounding, trade overlap/re-entry, position sizing units, and cost application. The near-total losses in the proxy screen make this a priority before interpreting the magnitude of returns.
2. Add calendar-aware data-quality validation and reconcile feed sessions; do not label every mechanically missing M5 bar a data error.
3. Complete a proper multi-timeframe implementation and independent chronological walk-forward for each registered school strategy, using frozen rules and comparable execution assumptions.
4. Obtain exact Exness symbol/account execution specifications and historical bid/ask or spread evidence; current fixed spread/slippage scenarios are estimates, not broker-calibrated simulation.
5. Freeze candidate code, parameters, risk, costs, and statistical plan before opening the reserved 20% once.

No parameter optimization or holdout access is authorized by this audit.


## Position-sizing interpretation

The multi-timeframe simulator sets quantity to the minimum of (a) the 1% equity stop-risk budget and (b) a fully-funded notional cap of available cash. It does not model broker leverage or margin. With the current 0.5% stop and the base spread/slippage assumptions, the cash/notional cap is expected to bind before the nominal 1% risk budget; therefore "1% risk_fraction" is a maximum sizing input, not proof that each trade risks 1% of equity. The actual modeled stop risk should be reported explicitly before comparing this backtest with a leveraged Exness account. This is a model-scope limitation, not a reason to increase leverage or change strategy rules.
