"""Explicit, hypothetical margin arithmetic for research scenarios.

This module does not emulate a broker's live margin engine. Callers must supply
account-currency notional and the leverage applicable to the scenario.
"""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class MarginCheck:
    required_margin: float
    available_margin: float
    affordable: bool


def check_margin_affordability(*, notional_per_lot_account_ccy, lots,
                               leverage, equity, used_margin=0.0):
    """Check a simple fixed-leverage scenario; no broker HMR/stop-out logic."""
    values = (notional_per_lot_account_ccy, lots, leverage, equity, used_margin)
    if not all(math.isfinite(float(v)) for v in values):
        raise ValueError("Margin inputs must be finite")
    if notional_per_lot_account_ccy <= 0 or lots <= 0 or leverage <= 0:
        raise ValueError("Notional, lots, and leverage must be positive")
    if equity <= 0 or used_margin < 0:
        raise ValueError("Equity must be positive and used_margin non-negative")
    required = notional_per_lot_account_ccy * lots / leverage
    available = max(0.0, equity - used_margin)
    return MarginCheck(required, available, required <= available)
