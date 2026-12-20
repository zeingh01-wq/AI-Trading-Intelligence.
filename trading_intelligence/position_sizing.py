"""Broker-explicit position sizing for XAUUSD research.

No broker defaults are embedded. The caller must supply contract and tick
specifications from the intended broker's official instrument sheet.
"""
from dataclasses import dataclass, asdict
import math


@dataclass(frozen=True)
class ContractSpec:
    contract_size: float
    tick_size: float
    tick_value_per_lot: float
    lot_step: float
    min_lot: float
    max_lot: float

    def validate(self):
        values = asdict(self)
        if not all(math.isfinite(float(v)) for v in values.values()):
            raise ValueError("Contract specifications must be finite")
        if any(v <= 0 for v in values.values()):
            raise ValueError("Contract specifications must be positive")
        if self.min_lot > self.max_lot or self.min_lot < self.lot_step:
            raise ValueError("Invalid minimum/maximum lot or lot step")


@dataclass(frozen=True)
class SizingResult:
    accepted: bool
    lots: float
    units: float
    risk_budget: float
    estimated_stop_loss: float
    estimated_round_trip_cost: float
    reason: str


def size_xauusd_position(*, equity, risk_fraction, entry_price, stop_price,
                         spec, spread_price=0.0, slippage_price=0.0,
                         commission_per_lot_per_side=0.0):
    """Size lots using broker tick value; return rejected rather than rounding up.

    Tick value is assumed to be quoted in account currency per tick per lot.
    Commission is account currency per lot per side. Spread and slippage are
    price distances for the full round trip. Financing and margin are omitted.
    """
    if not isinstance(spec, ContractSpec):
        raise TypeError("spec must be an explicit ContractSpec")
    spec.validate()
    inputs = (equity, risk_fraction, entry_price, stop_price, spread_price,
              slippage_price, commission_per_lot_per_side)
    if not all(math.isfinite(float(x)) for x in inputs):
        raise ValueError("Sizing inputs must be finite")
    if equity <= 0 or not 0 < risk_fraction <= 1:
        raise ValueError("Equity must be positive and risk_fraction in (0, 1]")
    if entry_price <= 0 or stop_price <= 0 or entry_price == stop_price:
        raise ValueError("Entry and stop must be positive and different")
    if min(spread_price, slippage_price, commission_per_lot_per_side) < 0:
        raise ValueError("Execution costs cannot be negative")

    risk_budget = equity * risk_fraction
    stop_ticks = abs(entry_price - stop_price) / spec.tick_size
    stop_risk_per_lot = stop_ticks * spec.tick_value_per_lot
    execution_ticks = (spread_price + 2 * slippage_price) / spec.tick_size
    execution_cost_per_lot = (
        execution_ticks * spec.tick_value_per_lot
        + 2 * commission_per_lot_per_side
    )
    total_risk_per_lot = stop_risk_per_lot + execution_cost_per_lot
    if total_risk_per_lot <= 0:
        raise ValueError("Total risk per lot must be positive")

    raw_lots = min(risk_budget / total_risk_per_lot, spec.max_lot)
    lots = math.floor((raw_lots + 1e-12) / spec.lot_step) * spec.lot_step
    lots = round(lots, 10)
    if lots < spec.min_lot:
        return SizingResult(
            False, 0.0, 0.0, risk_budget, 0.0, 0.0,
            "minimum_lot_exceeds_risk_budget"
        )

    stop_loss = lots * stop_risk_per_lot
    round_trip_cost = lots * execution_cost_per_lot
    return SizingResult(
        True, lots, lots * spec.contract_size, risk_budget,
        stop_loss, round_trip_cost, "sized_with_explicit_broker_spec"
    )
