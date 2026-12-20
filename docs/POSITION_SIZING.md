# Broker-explicit XAUUSD position sizing

`size_xauusd_position` is a standalone research utility. It does not change
the current backtest engine and does not infer any broker's XAUUSD contract.

Before using it, obtain and verify the intended broker's official instrument
specification: contract size, tick size, tick value in the account currency,
minimum lot, lot step, and maximum lot. Supply these values explicitly through
`ContractSpec`; there are deliberately no defaults.

The sizing calculation divides the account risk budget by the estimated
stop-distance loss plus estimated round-trip spread, slippage, and commissions.
It rounds volume down to the broker lot step and rejects a trade if the minimum
lot would exceed the risk budget. It never rounds volume upward to force a
trade.

## Important limitations

- Tick value is assumed constant and expressed in account currency per tick
  per lot. Verify conversion behavior with the broker, especially for a
  non-USD account.
- Spread and slippage inputs are price distances; the supplied spread is the
  full round-trip spread estimate and slippage is applied twice.
- Commission is account currency per lot per side.
- Financing, swaps, margin, leverage, stop execution gaps, variable spreads,
  partial fills, and broker-specific stop-distance rules are not modeled.
- The function is not connected to the MTF backtester or any live order path.
  Integration requires a broker-specific validated execution model and new
  end-to-end tests.

This utility is not evidence of a profitable strategy and must not be used for
live orders without independent verification of the broker contract sheet.
