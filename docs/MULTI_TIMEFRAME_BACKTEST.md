# Multi-timeframe backtest execution model

`run_multi_timeframe_backtest` consumes M5 candles and the corresponding decision stream from `analyze_multi_timeframe`.

- A decision timestamp must equal the close of its M5 candle.
- The decision from candle i is executed no earlier than candle i+1 open.
- Both BUY and SELL (short) decisions are supported in the simulator.
- Position size is capped by a fixed risk fraction and by a no-leverage notional cap. Risk sizing includes the modeled stop fill plus round-trip spread, slippage, and percentage fees; a gap through the stop can still exceed the planned risk.
- Entry/exit fills include configurable half-spread and slippage; fees are charged on both sides. The default commission is zero for the selected Exness Standard research profile; set an explicit non-zero fee when testing another account.
- Stops and targets are checked on every M5 candle. If the OHLC range could touch both, the adverse stop is applied first.
- Gaps through stops are filled at the worse open. Target gaps are conservatively filled at the target.
- Opposite BUY/SELL decisions close an existing position; the simulator does not reverse on the same bar. An explicit EXIT action closes an existing position without opening a short when flat.
- Positions still open at the end are liquidated at the final available close with exit spread, slippage, and fees; the trade is recorded as `end_of_data`. Final equity and trade statistics therefore use a realized basis.

## Explicit limitations

This is a simplified research simulator, not a broker execution model. It does not model margin calls, leverage, swaps/financing, variable spreads, market impact, partial fills, contract size, tick value, minimum lot size, or broker-specific XAUUSD rules. A fixed percentage stop is not a substitute for a volatility- or structure-based risk model. Results must be treated as provisional until calibrated to the chosen broker's contract and real, licensed historical data.


## CLI workflow

With four licensed CSV exports whose timestamps are candle-open times:

```bash
python main.py analyze-xauusd \
  --h4 XAUUSD_H4.csv \
  --h1 XAUUSD_H1.csv \
  --m15 XAUUSD_M15.csv \
  --m5 XAUUSD_M5.csv \
  --output results_mtf
```

The output directory contains `summary.json`, `decisions.json`, `trades.csv`, and `equity_curve.csv`. Costs and risk assumptions can be changed with `--fee`, `--spread-bps`, `--slippage-bps`, `--risk`, `--stop`, and `--target`. The Sharpe annualization shown by the CLI assumes 23 trading hours per day and 252 days; this is only a rough convention and should be replaced with the exact source/broker session calendar.
