"""Shared financial math utilities."""
from __future__ import annotations

from typing import List


def present_value(cash_flows: List[float], rate: float) -> float:
    """Compute PV of a cash-flow series at a constant discount rate."""
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))


def future_value(pv: float, rate: float, periods: int) -> float:
    return pv * (1 + rate) ** periods


def percent_format(value: float, decimals: int = 2) -> str:
    return f"{value * 100:.{decimals}f}%"


def currency_format(value: float) -> str:
    return f"${value:,.0f}"
