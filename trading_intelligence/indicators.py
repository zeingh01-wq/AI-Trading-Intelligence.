"""Pure-Python technical indicators."""

def sma(values, period):
    if period <= 0:
        raise ValueError("period must be positive")
    out = [None] * len(values)
    total = 0.0
    for i, value in enumerate(values):
        total += float(value)
        if i >= period:
            total -= float(values[i-period])
        if i >= period - 1:
            out[i] = total / period
    return out

def rsi(values, period=14):
    if period <= 0:
        raise ValueError("period must be positive")
    out = [None] * len(values)
    if len(values) <= period:
        return out
    gains = [max(float(values[i]) - float(values[i-1]), 0.0) for i in range(1, len(values))]
    losses = [max(float(values[i-1]) - float(values[i]), 0.0) for i in range(1, len(values))]
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    def value(g, l):
        if l == 0:
            return 100.0 if g > 0 else 50.0
        return 100.0 - 100.0 / (1.0 + g / l)
    out[period] = value(avg_gain, avg_loss)
    for i in range(period + 1, len(values)):
        change_index = i - 1
        avg_gain = (avg_gain * (period - 1) + gains[change_index]) / period
        avg_loss = (avg_loss * (period - 1) + losses[change_index]) / period
        out[i] = value(avg_gain, avg_loss)
    return out
