"""Explicit registry of independently evaluated strategy hypotheses."""
from .strategies import (sma_crossover_signals, rsi_reversion_signals,
                         breakout_signals)

STRATEGY_REGISTRY = {
    "sma_crossover": {
        "label": "SMA crossover",
        "family": "trend_following",
        "signal_function": sma_crossover_signals,
    },
    "rsi_reversion": {
        "label": "RSI threshold recovery",
        "family": "mean_reversion",
        "signal_function": rsi_reversion_signals,
    },
    "breakout": {
        "label": "Prior-window breakout",
        "family": "momentum",
        "signal_function": breakout_signals,
    },
}


def generate_registered_signals(candles, strategy_name, **parameters):
    if strategy_name not in STRATEGY_REGISTRY:
        raise ValueError(f"Unknown strategy: {strategy_name}")
    return STRATEGY_REGISTRY[strategy_name]["signal_function"](candles, **parameters)
