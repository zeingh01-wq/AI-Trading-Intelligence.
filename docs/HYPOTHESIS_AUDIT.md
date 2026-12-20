# Audit of the 15 research hypotheses

This is a static rule-definition audit, not a claim that the hypotheses are profitable or that they reproduce discretionary trading schools. All 15 are research candidates only.

## Rule-based candidates (12)

| ID | Family | Implemented rule | Interpretation limit |
|---|---|---|---|
| wyckoff_spring_upthrust | Wyckoff | Prior rolling support/resistance sweep and close back inside, with relative tick-volume threshold | Mechanical spring/upthrust proxy; no full accumulation/distribution phase analysis |
| wyckoff_sos_sow | Wyckoff | Close breakout beyond prior range with high relative tick volume and close-location filter | SOS/SOW breakout proxy, not full Wyckoff campaign/context |
| wyckoff_secondary_test | Wyckoff | Low tick-volume retest near prior rolling support/resistance | Retest proxy; no prior confirmed spring or phase state is required |
| smc_liquidity_sweep | SMC/ICT | Sweep of prior rolling high/low followed by close back inside | Liquidity-sweep proxy; rolling extrema are not verified institutional liquidity pools |
| smc_displacement_fvg | SMC/ICT | Large candle body plus three-candle price gap condition | Displacement/FVG proxy; no order-block validation or discretionary context |
| smc_bos_choch | SMC/ICT | Break of a pivot only after right-side candles confirm it | Confirmed-pivot BOS/CHOCH proxy; confirmation delay is intentional to avoid look-ahead |
| volume_vwap_reclaim | Volume/Market Profile | Rolling tick-volume-weighted typical-price VWAP reclaim | Tick-volume VWAP, not centralized traded volume |
| volume_relative_breakout | Volume/Market Profile | Prior-range breakout with relative tick-volume filter | Relative tick-volume breakout, not exchange volume confirmation |
| volume_poc_proxy_reversion | Volume/Market Profile | Reversion through the highest tick-volume close-price bin | Coarse close-bin POC proxy, not true volume-at-price Market Profile |
| quant_sma_crossover | Quantitative | Fast/slow SMA crossover | Simple trend baseline |
| quant_rsi_reversion | Quantitative | RSI threshold recovery/exit | Simple mean-reversion baseline |
| quant_breakout | Quantitative | Break of a strictly prior rolling high/low | Simple momentum baseline |

## Fold-local ML candidates (3)

| ID | Family | Training target / model | Interpretation limit |
|---|---|---|---|
| ml_momentum_logistic | Machine learning | Logistic classifier trained per chronological fold to estimate a future directional label | Small interpretable baseline; output is not calibrated confidence |
| ml_mean_reversion_logistic | Machine learning | Fold-local logistic model using RSI, deviation, returns, volume ratio and candle body features | Requires adequate labels and nested selection controls |
| ml_volatility_regime_filter | Machine learning | Fold-local logistic model classifying future realized volatility relative to the training-fold median; used with a simple trend trigger | A research filter proxy, not a standalone volatility forecast or validated risk model |

## Static audit findings and controls

- The registry contains 12 rule-based candidates; the ML module contains 3 additional fold-local candidates: 15 total.
- Each rule-based candidate is generated independently. Comparison uses common execution assumptions and does not create an ensemble or optimize parameters.
- ML scaling, fitting, and future-label construction are fold-local; future labels are confined to the training window. This must remain covered by leakage tests.
- Signals are stamped at the completed candle and the comparison runner schedules execution at the next M5 open.
- The volume family uses Dukascopy tick volume. It must not be described as centralized exchange volume or true traded volume at price.
- The current matrix is a set of simplified, falsifiable proxies. It does not yet include a full order-block engine, complete Wyckoff phase-state engine, or exchange-grade volume profile.
- The first screening results were negative. No candidate should be selected because it is merely the least negative.
- Any future parameter search or model selection across these 15 candidates creates multiple-testing/selection risk. Keep all tuning in development data, use nested chronological validation where selection is repeated, freeze one candidate before the reserved final holdout, and disclose the entire candidate family tested.

## Release decision

All 15 remain **unapproved research hypotheses**. Passing unit tests establishes implementation behavior only; it does not validate the trading concept, broker execution, statistical edge, or future performance.
