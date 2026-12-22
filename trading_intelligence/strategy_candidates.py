"""Pre-registered multi-timeframe XAUUSD strategy candidates.

All conditions use only completed candles. A decision is stamped at each M5
close and is intended for execution at the next M5 open. These are research
hypotheses, not optimized or approved strategies.
"""
from datetime import timedelta
from bisect import bisect_right

from .indicators import rsi, sma
from .multi_timeframe import _trend, _validate_series
from .timeframes import _seconds, _utc


CANDIDATE_REGISTRY = {
    "mtf_trend_pullback_reclaim": {
        "family": "trend_following",
        "hypothesis": "Trade a completed M15 SMA20 pullback reclaim in the H4/H1 aligned trend, confirmed by an M5 break of the prior candle.",
        "parameters": {"trend_fast": 10, "trend_slow": 30, "m15_sma": 20},
    },
    "mtf_volatility_expansion_breakout": {
        "family": "volatility_momentum",
        "hypothesis": "Trade an M15 prior-range breakout only with aligned H4/H1 trend and an M5 range-expansion close.",
        "parameters": {"trend_fast": 10, "trend_slow": 30, "m15_lookback": 20, "m5_range_window": 20, "range_factor": 1.2},
    },
    "mtf_range_reversion": {
        "family": "mean_reversion",
        "hypothesis": "Fade an M15 RSI recovery from an extreme only when H4/H1 are not aligned and M5 confirms reversal.",
        "parameters": {"trend_fast": 10, "trend_slow": 30, "rsi_period": 14, "oversold": 30, "overbought": 70},
    },
}


def _completed_count(stamps, decision_time, timeframe):
    latest_open = decision_time - timedelta(seconds=_seconds(timeframe))
    return bisect_right(stamps, latest_open)


def _near_close(candle, direction, fraction=0.25):
    span = candle.high - candle.low
    if span <= 0:
        return False
    location = (candle.close - candle.low) / span
    return location >= 1 - fraction if direction > 0 else location <= fraction


def analyze_strategy_candidate(h4, h1, m15, m5, candidate, **overrides):
    """Return causal BUY/SELL/WAIT decisions for one frozen candidate."""
    if candidate not in CANDIDATE_REGISTRY:
        raise ValueError(f"Unknown candidate: {candidate}")
    defaults = CANDIDATE_REGISTRY[candidate]["parameters"]
    params = {**defaults, **overrides}
    h4_times = _validate_series(h4, "4h", "H4")
    h1_times = _validate_series(h1, "1h", "H1")
    m15_times = _validate_series(m15, "15m", "M15")
    m5_times = _validate_series(m5, "5m", "M5")
    decisions = []

    m15_closes = [c.close for c in m15]
    m15_sma = sma(m15_closes, params.get("m15_sma", 20))
    m15_rsi = rsi(m15_closes, params.get("rsi_period", 14))
    for i, candle in enumerate(m5):
        decision_time = _utc(candle.timestamp) + timedelta(minutes=5)
        hc4 = _completed_count(h4_times, decision_time, "4h")
        hc1 = _completed_count(h1_times, decision_time, "1h")
        hm15 = _completed_count(m15_times, decision_time, "15m")
        h4_done = h4[:hc4]
        h1_done = h1[:hc1]
        m15_done = m15[:hm15]
        action = "WAIT"
        reason = "conditions_not_met"

        if candidate == "mtf_trend_pullback_reclaim":
            if (len(h4_done) >= params["trend_slow"] and
                len(h1_done) >= params["trend_slow"] and hm15 >= 2 and i >= 1):
                d4, _ = _trend(h4_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"])
                d1, _ = _trend(h1_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"])
                j = hm15 - 1
                direction = d4 if d4 == d1 else 0
                if direction and m15_sma[j] is not None and m15_sma[j-1] is not None:
                    reclaim = (m15_closes[j-1] <= m15_sma[j-1] and m15_closes[j] > m15_sma[j]) if direction > 0 else (m15_closes[j-1] >= m15_sma[j-1] and m15_closes[j] < m15_sma[j])
                    m5_confirm = candle.close > m5[i-1].high if direction > 0 else candle.close < m5[i-1].low
                    if reclaim and m5_confirm:
                        action = "BUY" if direction > 0 else "SELL"
                        reason = "aligned_trend_m15_reclaim_m5_confirmation"

        elif candidate == "mtf_volatility_expansion_breakout":
            window = params["m5_range_window"]
            if (len(h4_done) >= params["trend_slow"] and
                len(h1_done) >= params["trend_slow"] and
                hm15 > params["m15_lookback"] and i >= window):
                d4, _ = _trend(h4_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"])
                d1, _ = _trend(h1_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"])
                direction = d4 if d4 == d1 else 0
                j = hm15 - 1
                prior = m15[j-params["m15_lookback"]:j]
                if direction > 0:
                    setup = m15_done[j].close > max(x.high for x in prior)
                elif direction < 0:
                    setup = m15_done[j].close < min(x.low for x in prior)
                else:
                    setup = False
                avg_range = sum(x.high-x.low for x in m5[i-window:i]) / window
                expansion = avg_range > 0 and candle.high-candle.low >= avg_range*params["range_factor"]
                if setup and expansion and _near_close(candle, direction):
                    action = "BUY" if direction > 0 else "SELL"
                    reason = "aligned_trend_m15_breakout_m5_range_expansion"

        elif candidate == "mtf_range_reversion":
            if hm15 >= 2 and i >= 1:
                j = hm15 - 1
                d4, _ = _trend(h4_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"]) if len(h4_done) >= params["trend_slow"] else (0, "insufficient")
                d1, _ = _trend(h1_done[-params["trend_slow"]:], params["trend_fast"], params["trend_slow"]) if len(h1_done) >= params["trend_slow"] else (0, "insufficient")
                neutral_context = not (d4 == d1 and d4 != 0)
                if neutral_context and m15_rsi[j] is not None and m15_rsi[j-1] is not None:
                    long_recovery = m15_rsi[j-1] <= params["oversold"] and m15_rsi[j] > params["oversold"]
                    short_recovery = m15_rsi[j-1] >= params["overbought"] and m15_rsi[j] < params["overbought"]
                    if long_recovery and candle.close > m5[i-1].high:
                        action, reason = "BUY", "neutral_higher_tf_oversold_recovery"
                    elif short_recovery and candle.close < m5[i-1].low:
                        action, reason = "SELL", "neutral_higher_tf_overbought_recovery"

        decisions.append({
            "decision_time": decision_time.isoformat(),
            "action": action,
            "reason": reason,
            "candidate": candidate,
        })
    return decisions
