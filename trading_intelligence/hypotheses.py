"""Independent, causal OHLCV research hypotheses across four rule-based families.

Signal convention: +1 BUY, -1 SELL, 0 WAIT. All signals are emitted only
after the current candle has closed and must execute no earlier than the next
bar. Volume features use tick volume where that is the only available field.
"""
from .indicators import rsi, sma
from .strategies import sma_crossover_signals, rsi_reversion_signals, breakout_signals


def _average(values):
    return sum(values) / len(values) if values else 0.0


def _validate_windows(lookback, volume_window=None):
    if lookback <= 1 or (volume_window is not None and volume_window <= 1):
        raise ValueError("Lookback windows must be greater than one")


def wyckoff_spring_upthrust(candles, lookback=20, volume_window=20, volume_factor=1.2):
    _validate_windows(lookback, volume_window)
    if volume_factor <= 0:
        raise ValueError("volume_factor must be positive")
    signals = [0] * len(candles)
    for i in range(max(lookback, volume_window), len(candles)):
        prior = candles[i-lookback:i]
        avg_volume = _average([c.volume for c in candles[i-volume_window:i]])
        if avg_volume <= 0 or candles[i].volume < avg_volume * volume_factor:
            continue
        support = min(c.low for c in prior)
        resistance = max(c.high for c in prior)
        if candles[i].low < support and candles[i].close > support:
            signals[i] = 1
        elif candles[i].high > resistance and candles[i].close < resistance:
            signals[i] = -1
    return signals


def wyckoff_sos_sow(candles, lookback=20, volume_window=20, volume_factor=1.5,
                    close_location=0.75):
    _validate_windows(lookback, volume_window)
    if volume_factor <= 0 or not 0.5 < close_location < 1:
        raise ValueError("Invalid volume factor or close location")
    signals = [0] * len(candles)
    for i in range(max(lookback, volume_window), len(candles)):
        candle = candles[i]
        prior = candles[i-lookback:i]
        avg_volume = _average([c.volume for c in candles[i-volume_window:i]])
        spread = candle.high - candle.low
        if avg_volume <= 0 or spread <= 0 or candle.volume < avg_volume * volume_factor:
            continue
        location = (candle.close - candle.low) / spread
        if candle.close > max(c.high for c in prior) and location >= close_location:
            signals[i] = 1
        elif candle.close < min(c.low for c in prior) and location <= 1 - close_location:
            signals[i] = -1
    return signals


def wyckoff_secondary_test(candles, lookback=20, volume_window=20,
                           tolerance=0.001, low_volume_ratio=0.8):
    _validate_windows(lookback, volume_window)
    if tolerance < 0 or not 0 < low_volume_ratio < 1:
        raise ValueError("Invalid retest tolerance or volume ratio")
    signals = [0] * len(candles)
    for i in range(max(lookback, volume_window), len(candles)):
        candle = candles[i]
        prior = candles[i-lookback:i]
        avg_volume = _average([c.volume for c in candles[i-volume_window:i]])
        if avg_volume <= 0 or candle.volume > avg_volume * low_volume_ratio:
            continue
        support = min(c.low for c in prior)
        resistance = max(c.high for c in prior)
        if candle.low <= support * (1 + tolerance) and candle.close > support and candle.close > candle.open:
            signals[i] = 1
        elif candle.high >= resistance * (1 - tolerance) and candle.close < resistance and candle.close < candle.open:
            signals[i] = -1
    return signals


def smc_liquidity_sweep(candles, lookback=20):
    _validate_windows(lookback)
    signals = [0] * len(candles)
    for i in range(lookback, len(candles)):
        prior = candles[i-lookback:i]
        low, high = min(c.low for c in prior), max(c.high for c in prior)
        if candles[i].low < low and candles[i].close > low:
            signals[i] = 1
        elif candles[i].high > high and candles[i].close < high:
            signals[i] = -1
    return signals


def smc_displacement_fvg(candles, range_window=20, displacement_factor=1.5):
    _validate_windows(range_window)
    if displacement_factor <= 0:
        raise ValueError("displacement_factor must be positive")
    signals = [0] * len(candles)
    for i in range(max(2, range_window), len(candles)):
        candle = candles[i]
        avg_range = _average([c.high - c.low for c in candles[i-range_window:i]])
        body = abs(candle.close - candle.open)
        if avg_range <= 0 or body < avg_range * displacement_factor:
            continue
        if candle.close > candle.open and candle.low > candles[i-2].high:
            signals[i] = 1
        elif candle.close < candle.open and candle.high < candles[i-2].low:
            signals[i] = -1
    return signals


def smc_bos_choch(candles, lookback=50, swing_radius=3):
    """Break of the latest confirmed pivot; a mechanical structure proxy."""
    _validate_windows(lookback)
    if swing_radius <= 0 or lookback <= swing_radius * 2:
        raise ValueError("lookback must exceed twice the positive swing_radius")
    signals = [0] * len(candles)
    for i in range(lookback, len(candles)):
        start = max(0, i - lookback)
        confirmed_highs, confirmed_lows = [], []
        # A pivot is usable only after its right-side confirmation candles exist.
        for pivot in range(start + swing_radius, i - swing_radius):
            left = candles[pivot-swing_radius:pivot]
            right = candles[pivot+1:pivot+swing_radius+1]
            if all(candles[pivot].high > item.high for item in left + right):
                confirmed_highs.append((pivot, candles[pivot].high))
            if all(candles[pivot].low < item.low for item in left + right):
                confirmed_lows.append((pivot, candles[pivot].low))
        if not confirmed_highs or not confirmed_lows:
            continue
        swing_high = confirmed_highs[-1][1]
        swing_low = confirmed_lows[-1][1]
        if candles[i-1].close <= swing_high < candles[i].close:
            signals[i] = 1
        elif candles[i-1].close >= swing_low > candles[i].close:
            signals[i] = -1
    return signals


def volume_vwap_reclaim(candles, lookback=20):
    _validate_windows(lookback)
    signals = [0] * len(candles)
    vwap_values = [None] * len(candles)
    for i in range(lookback - 1, len(candles)):
        window = candles[i-lookback+1:i+1]
        total_volume = sum(max(c.volume, 0.0) for c in window)
        if total_volume <= 0:
            continue
        vwap_values[i] = sum(
            ((c.high + c.low + c.close) / 3) * max(c.volume, 0.0)
            for c in window
        ) / total_volume
    for i in range(lookback, len(candles)):
        prev_vwap, current_vwap = vwap_values[i-1], vwap_values[i]
        if prev_vwap is None or current_vwap is None:
            continue
        if candles[i-1].close <= prev_vwap and candles[i].close > current_vwap:
            signals[i] = 1
        elif candles[i-1].close >= prev_vwap and candles[i].close < current_vwap:
            signals[i] = -1
    return signals


def volume_relative_breakout(candles, lookback=20, volume_window=20, volume_factor=1.8):
    _validate_windows(lookback, volume_window)
    if volume_factor <= 0:
        raise ValueError("volume_factor must be positive")
    signals = [0] * len(candles)
    for i in range(max(lookback, volume_window), len(candles)):
        avg_volume = _average([c.volume for c in candles[i-volume_window:i]])
        if avg_volume <= 0 or candles[i].volume < avg_volume * volume_factor:
            continue
        prior = candles[i-lookback:i]
        if candles[i].close > max(c.high for c in prior):
            signals[i] = 1
        elif candles[i].close < min(c.low for c in prior):
            signals[i] = -1
    return signals


def volume_poc_proxy_reversion(candles, lookback=40, bin_size=0.5):
    """Tick-volume-weighted close-bin POC proxy, not a true volume-at-price profile."""
    _validate_windows(lookback)
    if bin_size <= 0:
        raise ValueError("bin_size must be positive")
    signals = [0] * len(candles)
    for i in range(lookback, len(candles)):
        bins = {}
        for candle in candles[i-lookback:i]:
            key = int(candle.close / bin_size)
            bins[key] = bins.get(key, 0.0) + max(candle.volume, 0.0)
        if not bins or max(bins.values()) <= 0:
            continue
        poc = (max(bins, key=bins.get) + 0.5) * bin_size
        if candles[i-1].close <= poc and candles[i].close > poc:
            signals[i] = 1
        elif candles[i-1].close >= poc and candles[i].close < poc:
            signals[i] = -1
    return signals


HYPOTHESIS_REGISTRY = {
    "wyckoff_spring_upthrust": {
        "family": "wyckoff", "label": "Spring/upthrust + relative tick volume",
        "function": wyckoff_spring_upthrust,
    },
    "wyckoff_sos_sow": {
        "family": "wyckoff", "label": "Sign of strength/weakness breakout",
        "function": wyckoff_sos_sow,
    },
    "wyckoff_secondary_test": {
        "family": "wyckoff", "label": "Low-volume support/resistance retest proxy",
        "function": wyckoff_secondary_test,
    },
    "smc_liquidity_sweep": {
        "family": "smc_ict", "label": "Liquidity sweep and reclaim proxy",
        "function": smc_liquidity_sweep,
    },
    "smc_displacement_fvg": {
        "family": "smc_ict", "label": "Displacement with three-bar FVG proxy",
        "function": smc_displacement_fvg,
    },
    "smc_bos_choch": {
        "family": "smc_ict", "label": "Rolling swing BOS/CHOCH proxy",
        "function": smc_bos_choch,
    },
    "volume_vwap_reclaim": {
        "family": "volume_profile", "label": "Tick-volume VWAP reclaim",
        "function": volume_vwap_reclaim,
    },
    "volume_relative_breakout": {
        "family": "volume_profile", "label": "Relative tick-volume breakout",
        "function": volume_relative_breakout,
    },
    "volume_poc_proxy_reversion": {
        "family": "volume_profile", "label": "Tick-volume close-bin POC proxy",
        "function": volume_poc_proxy_reversion,
    },
    "quant_sma_crossover": {
        "family": "quantitative", "label": "SMA trend crossover",
        "function": sma_crossover_signals,
    },
    "quant_rsi_reversion": {
        "family": "quantitative", "label": "RSI threshold recovery",
        "function": rsi_reversion_signals,
    },
    "quant_breakout": {
        "family": "quantitative", "label": "Prior-window breakout",
        "function": breakout_signals,
    },
}


def generate_hypothesis_signals(candles, hypothesis_name, **parameters):
    if hypothesis_name not in HYPOTHESIS_REGISTRY:
        raise ValueError(f"Unknown hypothesis: {hypothesis_name}")
    signals = HYPOTHESIS_REGISTRY[hypothesis_name]["function"](
        candles, **parameters
    )
    if len(signals) != len(candles) or any(value not in (-1, 0, 1) for value in signals):
        raise ValueError("Hypothesis must return one -1/0/1 signal per candle")
    return signals
