"""Pure-Python fold-local ML hypotheses with strict chronological training.

All features use current or earlier completed candles. Labels use future candles
only inside each fold's training window. Standardization and model fitting are
recomputed from that training window; no test labels or test statistics enter
training.
"""
import math
from statistics import median

from .indicators import rsi, sma
from .metrics import evaluate_performance
from .multi_timeframe_backtest import run_multi_timeframe_backtest
from .strategies import sma_crossover_signals
from .timeframes import _utc


ML_HYPOTHESES = {
    "ml_momentum_logistic": {
        "family": "machine_learning",
        "label": "Fold-local logistic momentum classifier",
    },
    "ml_mean_reversion_logistic": {
        "family": "machine_learning",
        "label": "Fold-local logistic mean-reversion classifier",
    },
    "ml_volatility_regime_filter": {
        "family": "machine_learning",
        "label": "Fold-local logistic volatility-regime filter",
    },
}


def _mean(values):
    return sum(values) / len(values) if values else 0.0


def _std(values):
    if len(values) < 2:
        return 0.0
    avg = _mean(values)
    return math.sqrt(sum((value - avg) ** 2 for value in values) / (len(values) - 1))


def _feature_matrix(candles, model_name):
    closes = [c.close for c in candles]
    volumes = [max(c.volume, 0.0) for c in candles]
    ranges = [c.high - c.low for c in candles]
    fast, slow = sma(closes, 10), sma(closes, 30)
    rsi_values = rsi(closes, 14)
    returns = [None] + [
        closes[i] / closes[i-1] - 1.0 for i in range(1, len(closes))
    ]
    features = [None] * len(candles)

    for i in range(30, len(candles)):
        if fast[i] is None or slow[i] is None or rsi_values[i] is None:
            continue
        prior_volume = _mean(volumes[i-20:i])
        volume_ratio = volumes[i] / prior_volume if prior_volume > 0 else 1.0
        r1 = returns[i]
        r3 = closes[i] / closes[i-3] - 1.0
        r6 = closes[i] / closes[i-6] - 1.0
        trend_gap = fast[i] / slow[i] - 1.0 if slow[i] else 0.0

        if model_name == "ml_momentum_logistic":
            vector = [r1, r3, r6, trend_gap, rsi_values[i] / 100.0, volume_ratio]
        elif model_name == "ml_mean_reversion_logistic":
            window = closes[i-19:i+1]
            deviation = _std(window)
            zscore = (closes[i] - _mean(window)) / deviation if deviation else 0.0
            candle_range = ranges[i]
            body_ratio = (closes[i] - candles[i].open) / candle_range if candle_range else 0.0
            vector = [rsi_values[i] / 100.0, zscore, r1, r3, volume_ratio, body_ratio]
        elif model_name == "ml_volatility_regime_filter":
            short_vol = _std([x for x in returns[i-5:i+1] if x is not None])
            long_vol = _std([x for x in returns[i-23:i+1] if x is not None])
            range_ratio = _mean(ranges[i-19:i+1]) / closes[i]
            vector = [short_vol, long_vol, range_ratio, volume_ratio, abs(r1), trend_gap]
        else:
            raise ValueError(f"Unknown ML hypothesis: {model_name}")

        if all(math.isfinite(value) for value in vector):
            features[i] = vector
    return features


def _future_direction_label(candles, index, horizon):
    return 1 if candles[index + horizon].close > candles[index].close else 0


def _future_volatility(candles, index, horizon):
    values = []
    for offset in range(1, horizon + 1):
        previous = candles[index + offset - 1].close
        current = candles[index + offset].close
        values.append(current / previous - 1.0)
    return _mean([abs(value) for value in values])


def _fit_logistic(samples, labels, epochs=100, learning_rate=0.15, l2=0.01):
    if len(samples) < 100:
        return None
    width = len(samples[0])
    means = [_mean([row[j] for row in samples]) for j in range(width)]
    deviations = [_std([row[j] for row in samples]) for j in range(width)]
    deviations = [value if value > 1e-12 else 1.0 for value in deviations]
    scaled = [
        [(row[j] - means[j]) / deviations[j] for j in range(width)]
        for row in samples
    ]
    weights = [0.0] * width
    bias = 0.0
    count = len(scaled)

    for _ in range(epochs):
        grad = [0.0] * width
        grad_bias = 0.0
        for row, label in zip(scaled, labels):
            score = max(-30.0, min(30.0, bias + sum(w*x for w, x in zip(weights, row))))
            probability = 1.0 / (1.0 + math.exp(-score))
            error = probability - label
            grad_bias += error
            for j, value in enumerate(row):
                grad[j] += error * value
        for j in range(width):
            weights[j] -= learning_rate * (grad[j] / count + l2 * weights[j])
        bias -= learning_rate * grad_bias / count

    return {
        "weights": weights, "bias": bias,
        "means": means, "deviations": deviations,
        "training_samples": count,
        "positive_label_rate": _mean(labels),
    }


def _predict(model, vector):
    if model is None or vector is None:
        return None
    scaled = [
        (value - mean_value) / deviation
        for value, mean_value, deviation in zip(
            vector, model["means"], model["deviations"]
        )
    ]
    score = max(-30.0, min(30.0, model["bias"] + sum(
        weight * value for weight, value in zip(model["weights"], scaled)
    )))
    return 1.0 / (1.0 + math.exp(-score))


def _train_fold_model(candles, features, model_name, train_start, train_end,
                      horizon=3, volatility_horizon=12):
    samples, labels, future_vols = [], [], []
    label_horizon = volatility_horizon if model_name == "ml_volatility_regime_filter" else horizon
    last_index = train_end - label_horizon
    for index in range(max(train_start, 30), last_index):
        vector = features[index]
        if vector is None:
            continue
        if model_name == "ml_volatility_regime_filter":
            future_vols.append(_future_volatility(candles, index, volatility_horizon))
        else:
            labels.append(_future_direction_label(candles, index, horizon))
        samples.append(vector)

    if model_name == "ml_volatility_regime_filter":
        if len(future_vols) < 100:
            return None, None
        threshold = median(future_vols)
        labels = [1 if value > threshold else 0 for value in future_vols]
    else:
        threshold = None
    return _fit_logistic(samples, labels), threshold


def evaluate_ml_hypotheses_walk_forward(
    candles, warmup_size=8000, test_size=5000, step_size=None,
    initial_cash=10000.0, fee_rate=0.0005,
    spread_bps=2.0, slippage_bps=1.0,
    risk_fraction=0.01, stop_loss_pct=0.005, take_profit_pct=0.01,
    probability_high=0.55, probability_low=0.45,
    periods_per_year=252 * 23 * 12,
):
    """Train each ML candidate on prior bars only and score independent test folds."""
    if warmup_size <= 0 or test_size <= 0:
        raise ValueError("warmup_size and test_size must be positive")
    step = test_size if step_size is None else step_size
    if step <= 0:
        raise ValueError("step_size must be positive")
    if not 0.5 < probability_high < 1 or not 0 < probability_low < 0.5:
        raise ValueError("Invalid classification probability thresholds")
    if len(candles) < warmup_size + test_size:
        raise ValueError("Not enough candles for one complete ML test fold")

    features = {
        name: _feature_matrix(candles, name) for name in ML_HYPOTHESES
    }
    trend_signals = sma_crossover_signals(candles, 10, 30)
    starts = list(range(warmup_size, len(candles) - test_size + 1, step))
    reports = {}

    for model_name, metadata in ML_HYPOTHESES.items():
        folds = []
        for fold_number, start in enumerate(starts, 1):
            end = start + test_size
            train_start = max(0, start - warmup_size)
            model, regime_threshold = _train_fold_model(
                candles, features[model_name], model_name,
                train_start, start
            )
            decisions = []
            previous_probability = _predict(
                model, features[model_name][start - 1]
            )
            for index in range(start, end):
                probability = _predict(model, features[model_name][index])
                action = "WAIT"
                if model_name in ("ml_momentum_logistic", "ml_mean_reversion_logistic"):
                    if probability is not None and previous_probability is not None:
                        if probability >= probability_high and previous_probability < probability_high:
                            action = "BUY"
                        elif probability <= probability_low and previous_probability > probability_low:
                            action = "SELL"
                else:
                    if probability is not None and regime_threshold is not None:
                        if probability < probability_high and trend_signals[index] == 1:
                            action = "BUY"
                        elif probability < probability_high and trend_signals[index] == -1:
                            action = "SELL"
                previous_probability = probability
                decisions.append({
                    "decision_time": (
                        _utc(candles[index].timestamp)
                        .replace() .isoformat()
                    ),
                    "action": action,
                })
                # Decisions are at candle close, not at its open timestamp.
                decisions[-1]["decision_time"] = (
                    _utc(candles[index].timestamp).isoformat()
                )
                from datetime import timedelta
                decisions[-1]["decision_time"] = (
                    (_utc(candles[index].timestamp) + timedelta(minutes=5)).isoformat()
                )

            test_candles = candles[start:end]
            result = run_multi_timeframe_backtest(
                test_candles, decisions,
                initial_cash=initial_cash, fee_rate=fee_rate,
                spread_bps=spread_bps, slippage_bps=slippage_bps,
                risk_fraction=risk_fraction, stop_loss_pct=stop_loss_pct,
                take_profit_pct=take_profit_pct,
            )
            performance = evaluate_performance(
                result, test_candles, periods_per_year=periods_per_year
            )
            folds.append({
                "fold": fold_number,
                "train_start": candles[train_start].timestamp,
                "train_end": candles[start - 1].timestamp,
                "test_start": test_candles[0].timestamp,
                "test_end": test_candles[-1].timestamp,
                "training_samples": model["training_samples"] if model else 0,
                "positive_label_rate": model["positive_label_rate"] if model else None,
                "volatility_label_threshold": regime_threshold,
                "performance": performance,
                "trades": result.trade_rows(),
            })
        returns = [fold["performance"]["strategy_return_pct"] for fold in folds]
        reports[model_name] = {
            "family": metadata["family"],
            "label": metadata["label"],
            "folds": folds,
            "aggregate": {
                "fold_count": len(folds),
                "mean_test_return_pct": _mean(returns),
                "median_test_return_pct": median(returns),
                "positive_test_folds": sum(value > 0 for value in returns),
                "total_closed_trades": sum(
                    fold["performance"]["closed_trades"] for fold in folds
                ),
                "mean_max_drawdown_pct": _mean([
                    fold["performance"]["max_drawdown_pct"] for fold in folds
                ]),
            },
        }

    return {
        "models": reports,
        "protocol": {
            "chronological_folds": True,
            "training_and_scaling_use_training_rows_only": True,
            "training_labels_use_future_bars_only_within_training_window": True,
            "test_features_use_current_or_prior_completed_bars": True,
            "model_refit_each_fold": True,
            "no_test_data_in_training": True,
            "each_test_fold_starts_flat": True,
            "orders_execute_next_m5_open": True,
            "parameters_and_probability_thresholds_frozen": True,
            "warning": "Small samples and low trade counts are weak evidence; reserve a final untouched holdout.",
        },
    }
