"""Causal, descriptive market-regime labels for research (not trade signals).

The classifier uses only the current and prior completed candles. It is an
unvalidated feature: labels must not be interpreted as predictive probabilities.
"""
from statistics import median


def classify_market_regimes(candles, *, lookback=20, volatility_lookback=50,
                            trend_efficiency=0.35, range_efficiency=0.20,
                            high_volatility_ratio=1.50):
    """Return one regime record per candle using rolling OHLC information.

    Labels: unknown, high_volatility, trend_up, trend_down, range, transition.
    Efficiency is |net close change| / sum(|one-bar close changes|).
    Volatility ratio compares current rolling mean true range with the median
    of prior/current rolling mean true ranges. Thresholds are research defaults,
    not optimized parameters or evidence of profitability.
    """
    if lookback < 2 or volatility_lookback < 2:
        raise ValueError("lookback and volatility_lookback must be >= 2")
    if not 0 <= range_efficiency < trend_efficiency <= 1:
        raise ValueError("Require 0 <= range_efficiency < trend_efficiency <= 1")
    if high_volatility_ratio <= 0:
        raise ValueError("high_volatility_ratio must be positive")

    closes = [float(c.close) for c in candles]
    true_ranges = []
    for i, candle in enumerate(candles):
        high, low = float(candle.high), float(candle.low)
        previous_close = closes[i - 1] if i else float(candle.close)
        true_ranges.append(max(high - low, abs(high - previous_close),
                               abs(low - previous_close)))

    rolling_atr = []
    for i in range(len(candles)):
        start = i - lookback + 1
        rolling_atr.append(
            sum(true_ranges[start:i + 1]) / lookback if start >= 0 else None
        )

    output = []
    for i, candle in enumerate(candles):
        enough = i >= lookback and i >= lookback + volatility_lookback - 1
        if not enough or rolling_atr[i] is None:
            output.append({
                "timestamp": candle.timestamp, "regime": "unknown",
                "direction": 0, "efficiency_ratio": None,
                "volatility_ratio": None, "reason": "insufficient_history",
                "completed_bars": i + 1,
            })
            continue

        first = i - lookback
        net_change = closes[i] - closes[first]
        path = sum(abs(closes[j] - closes[j - 1])
                   for j in range(first + 1, i + 1))
        efficiency = abs(net_change) / path if path else 0.0
        baseline = median(rolling_atr[i - volatility_lookback + 1:i + 1])
        volatility_ratio = (rolling_atr[i] / baseline) if baseline > 0 else 1.0
        current_atr = rolling_atr[i]

        if volatility_ratio >= high_volatility_ratio:
            regime, direction, reason = "high_volatility", 0, "atr_expansion"
        elif efficiency >= trend_efficiency and abs(net_change) >= current_atr:
            direction = 1 if net_change > 0 else -1
            regime = "trend_up" if direction > 0 else "trend_down"
            reason = "directional_efficiency_and_atr_move"
        elif efficiency <= range_efficiency and abs(net_change) <= 0.5 * current_atr:
            regime, direction, reason = "range", 0, "low_efficiency_and_small_net_move"
        else:
            regime, direction, reason = "transition", 0, "mixed_directional_evidence"

        output.append({
            "timestamp": candle.timestamp, "regime": regime,
            "direction": direction, "efficiency_ratio": efficiency,
            "volatility_ratio": volatility_ratio,
            "reason": reason, "completed_bars": i + 1,
        })
    return output
