"""Dependence-aware uncertainty estimates for ordered trade outcomes.

Uses a circular moving-block bootstrap so adjacent trades remain grouped.
This is a diagnostic interval, not a guarantee; block length must be declared
before inspecting the final holdout result.
"""
import math
import random


def _quantile(values, probability):
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def moving_block_bootstrap_expectancy(
    trade_pnls, *, block_length=None, bootstrap_samples=5000,
    confidence_level=0.95, seed=20261220,
):
    """Estimate a percentile CI for mean PnL using circular contiguous blocks.

    trade_pnls must be net PnL per closed trade in chronological order,
    after the execution costs being evaluated. The resampling unit is a
    contiguous block of trades, not an individually shuffled trade.
    """
    values = list(trade_pnls)
    if len(values) < 2:
        raise ValueError("At least two chronologically ordered trades are required")
    if any(not isinstance(value, (int, float)) or not math.isfinite(value)
           for value in values):
        raise ValueError("trade_pnls must contain only finite numbers")
    if block_length is None:
        block_length = max(1, round(len(values) ** (1.0 / 3.0)))
    if not isinstance(block_length, int) or not 1 <= block_length <= len(values):
        raise ValueError("block_length must be an integer between 1 and trade count")
    if not isinstance(bootstrap_samples, int) or bootstrap_samples < 1000:
        raise ValueError("bootstrap_samples must be an integer >= 1000")
    if (not isinstance(confidence_level, (int, float))
            or not math.isfinite(confidence_level)
            or not 0.5 < confidence_level < 1.0):
        raise ValueError("confidence_level must be between 0.5 and 1")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    rng = random.Random(seed)
    count = len(values)
    means = []
    blocks_needed = math.ceil(count / block_length)
    for _ in range(bootstrap_samples):
        sample = []
        for _block in range(blocks_needed):
            start = rng.randrange(count)
            sample.extend(values[(start + offset) % count]
                          for offset in range(block_length))
        sample = sample[:count]
        means.append(sum(sample) / count)

    alpha = 1.0 - confidence_level
    lower = _quantile(means, alpha / 2.0)
    upper = _quantile(means, 1.0 - alpha / 2.0)
    return {
        "method": "circular_moving_block_bootstrap_percentile",
        "resampling_unit": "contiguous_chronological_trade_blocks",
        "trade_count": count,
        "block_length": block_length,
        "bootstrap_samples": bootstrap_samples,
        "confidence_level": confidence_level,
        "observed_expectancy_per_trade": sum(values) / count,
        "expectancy_ci_lower_bound": lower,
        "expectancy_ci_upper_bound": upper,
        "seed": seed,
        "warning": (
            "Dependence-aware diagnostic only. Report sensitivity to predeclared "
            "block lengths; do not choose block length after viewing holdout results. "
            "Use net trade PnL and a genuinely untouched chronological holdout."
        ),
    }
