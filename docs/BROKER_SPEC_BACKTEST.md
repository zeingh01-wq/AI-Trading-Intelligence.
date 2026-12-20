# Broker-spec-aware XAUUSD backtesting

The run_broker_spec_backtest function is the broker-contract-aware execution path for frozen M5 BUY/SELL/EXIT/WAIT decisions. It requires an explicit ContractSpec and sizes in lots using broker tick value and lot constraints.

## Required specifications

- contract_size: units per lot, retained by the sizing utility.
- tick_size: price movement represented by one tick.
- tick_value_per_lot: account-currency value of one tick for one lot.
- lot_step, min_lot, max_lot: broker lot constraints.

The caller must also supply account equity and execution assumptions. Commission is account currency per lot per side. Spread is a full quoted spread in basis points of mid-price; slippage is per side. No broker defaults are embedded.

## Accounting

PnL is signed price ticks multiplied by account-currency tick value and lots. Entry and exit fills include half-spread and per-side slippage. Both commission sides are charged. Sizing reserves risk for stop distance plus estimated round-trip spread, slippage, and commission, and rounds down to the broker lot step. If minimum lot breaches the risk budget, the trade is rejected.

Trade quantity is lots. Trade return_pct is net PnL as a percentage of the entry risk budget, not return on notional. Open positions are marked to a conservative liquidation estimate and closed at the final available close.

## Limitations

This remains a simplified research model, not an exact broker execution simulator. It does not model margin requirements, leverage, swaps/financing, account-currency conversion when tick value is not already in account currency, changing tick values, variable spreads, market impact, partial fills, liquidity, or intrabar tick paths. OHLC stop/target ambiguity is resolved conservatively. Verify every input against the intended broker's official XAUUSD contract specification. No broker has been selected or assumed. No live trading is supported.

## Python usage

Create ContractSpec from the selected broker's official instrument sheet, then pass it to run_broker_spec_backtest along with candles and frozen decisions. Do not fill specifications with generic online examples.
