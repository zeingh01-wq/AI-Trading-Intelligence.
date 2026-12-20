"""Leakage-safe chronological dataset splitting utilities."""


def chronological_split(items, train_fraction=0.70, validation_fraction=0.15):
    """Return train, validation, test slices without shuffling or overlap."""
    n = len(items)
    if n < 3:
        raise ValueError("At least 3 observations are required")
    if not 0 < train_fraction < 1 or not 0 < validation_fraction < 1:
        raise ValueError("Fractions must be between 0 and 1")
    if train_fraction + validation_fraction >= 1:
        raise ValueError("Train and validation fractions must sum to less than 1")
    train_end = int(n * train_fraction)
    validation_end = train_end + int(n * validation_fraction)
    if train_end < 1 or validation_end <= train_end or validation_end >= n:
        raise ValueError("Fractions produce an empty chronological split")
    return items[:train_end], items[train_end:validation_end], items[validation_end:]


def walk_forward_splits(items, train_size, test_size, step_size=None):
    """Yield rolling (train, test) windows; each test follows its train window."""
    n = len(items)
    if train_size <= 0 or test_size <= 0:
        raise ValueError("train_size and test_size must be positive")
    step = test_size if step_size is None else step_size
    if step <= 0:
        raise ValueError("step_size must be positive")
    windows = []
    test_start = train_size
    while test_start + test_size <= n:
        windows.append((items[test_start-train_size:test_start],
                        items[test_start:test_start+test_size]))
        test_start += step
    if not windows:
        raise ValueError("Not enough observations for one complete walk-forward window")
    return windows
