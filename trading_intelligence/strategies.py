"""Independent, causal signal generators for strategy research.

Signals are emitted on a completed candle and must only be executed on a later bar.
1 means long entry, -1 means exit/flat, 0 means no new instruction.
These are research hypotheses, not recommendations or evidence of profitability.
"""
from .indicators import rsi, sma


def sma_crossover_signals(candles, fast_period=10, slow_period=30):
    if fast_period <= 0 or slow_period <= fast_period:
        raise ValueError("Require 0 < fast_period < slow_period")
    closes = [c.close for c in candles]
    fast, slow = sma(closes, fast_period), sma(closes, slow_period)
    signals = [0] * len(candles)
    for i in range(1, len(candles)):
        if None in (fast[i-1], slow[i-1], fast[i], slow[i]):
            continue
        if fast[i] > slow[i] and fast[i-1] <= slow[i-1]:
            signals[i] = 1
        elif fast[i] < slow[i] and fast[i-1] >= slow[i-1]:
            signals[i] = -1
    return signals


def rsi_reversion_signals(candles, period=14, oversold=30, overbought=70):
    if period <= 0 or not 0 <= oversold < overbought <= 100:
        raise ValueError("Invalid RSI period or thresholds")
    values = rsi([c.close for c in candles], period)
    signals = [0] * len(candles)
    for i in range(1, len(values)):
        if values[i-1] is None or values[i] is None:
            continue
        if values[i-1] <= oversold and values[i] > oversold:
            signals[i] = 1
        elif values[i-1] >= overbought and values[i] < overbought:
            signals[i] = -1
    return signals


def breakout_signals(candles, lookback=20):
    if lookback <= 0:
        raise ValueError("lookback must be positive")
    signals = [0] * len(candles)
    for i in range(lookback, len(candles)):
        prior_high = max(c.high for c in candles[i-lookback:i])
        prior_low = min(c.low for c in candles[i-lookback:i])
        if candles[i].close > prior_high:
            signals[i] = 1
        elif candles[i].close < prior_low:
            signals[i] = -1
    return signals
