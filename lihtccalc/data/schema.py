"""
LIHTC data structures, constants, and field definitions.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Literal

# ---------------------------------------------------------------------------
# Applicable Percentage Rates (IRC §42(b))
# 9% credit: fixed at 9% for new construction (HERA 2008)
# 4% credit: fixed at 4% for acquisition / bond-financed (TCJA 2017 fix)
# ---------------------------------------------------------------------------
APPLICABLE_PERCENTAGES: Dict[str, float] = {
    "4pct": 0.0364,   # effective rate used by most state allocating agencies
    "9pct": 0.0900,
}

# 30% basis boost for Qualified Census Tracts and Difficult Development Areas
QCT_DDA_BOOST: float = 1.30

COMPLIANCE_PERIOD_YEARS: int = 15
EXTENDED_USE_PERIOD: int = 30  # total extended-use commitment

CREDIT_DELIVERY_YEARS: int = 10

# Recapture schedule: fraction of cumulative credits at risk by year of
# disposition within the 15-year compliance period.  Decreases 1/15 per year.
RECAPTURE_SCHEDULE: Dict[int, float] = {yr: (COMPLIANCE_PERIOD_YEARS - yr) / COMPLIANCE_PERIOD_YEARS
                                         for yr in range(1, COMPLIANCE_PERIOD_YEARS + 1)}

# IRS interest rate assumption for recapture penalty
RECAPTURE_INTEREST_RATE: float = 0.05

# Minimum set-aside elections (IRC §42(g))
MIN_SET_ASIDES: Dict[str, float] = {
    "20-50": 0.20,   # 20% units @ ≤50% AMI
    "40-60": 0.40,   # 40% units @ ≤60% AMI
    "average": None, # income-averaging election
}

AMI_LIMITS: Dict[str, float] = {
    "50pct": 0.50,
    "60pct": 0.60,
    "80pct": 0.80,
}


@dataclass
class LIHTCDeal:
    """Single LIHTC transaction.

    Parameters
    ----------
    project_name:
        Human-readable name of the development.
    total_dev_cost:
        Total development cost in dollars (land + hard + soft costs).
    eligible_basis_adjustment:
        Fraction of total_dev_cost that constitutes eligible basis
        (excludes land, commercial space, federal grants, etc.).
        Must be between 0 and 1.
    applicable_fraction_units:
        Ratio of low-income units to total units.
    applicable_fraction_floor_area:
        Ratio of low-income floor area to total floor area.
    credit_type:
        '4pct' for acquisition / bond-financed; '9pct' for new construction.
    placed_in_service_date:
        Date the project was placed in service (determines credit period start).
    qct_or_dda:
        True if the project is located in a Qualified Census Tract or
        Difficult Development Area (entitles to 130% basis boost).
    low_income_set_aside_pct:
        Minimum set-aside percentage committed (e.g. 0.40 for 40-60 election).
    total_units:
        Total residential units in the development.
    low_income_units:
        Number of units restricted to low-income households.
    """
    project_name: str
    total_dev_cost: float
    eligible_basis_adjustment: float
    applicable_fraction_units: float
    applicable_fraction_floor_area: float
    credit_type: Literal["4pct", "9pct"]
    placed_in_service_date: date
    qct_or_dda: bool
    low_income_set_aside_pct: float
    total_units: int = 100
    low_income_units: int = 100

    def __post_init__(self) -> None:
        if not 0 < self.eligible_basis_adjustment <= 1:
            raise ValueError("eligible_basis_adjustment must be in (0, 1]")
        if not 0 < self.applicable_fraction_units <= 1:
            raise ValueError("applicable_fraction_units must be in (0, 1]")
        if not 0 < self.applicable_fraction_floor_area <= 1:
            raise ValueError("applicable_fraction_floor_area must be in (0, 1]")
        if self.credit_type not in APPLICABLE_PERCENTAGES:
            raise ValueError(f"credit_type must be one of {list(APPLICABLE_PERCENTAGES)}")
        if not 0 < self.low_income_set_aside_pct <= 1:
            raise ValueError("low_income_set_aside_pct must be in (0, 1]")


@dataclass
class CreditResult:
    """Structured result from credit calculations with a human-readable summary."""
    deal_name: str
    eligible_basis: float
    boosted_basis: float
    qualified_basis: float
    applicable_fraction: float
    annual_credit: float
    total_credits_10yr: float
    credit_type: str
    qct_dda_boost_applied: bool

    def summary(self) -> str:
        lines = [
            f"=== LIHTC Credit Summary: {self.deal_name} ===",
            f"  Credit type          : {self.credit_type}",
            f"  QCT/DDA boost        : {'Yes (130%)' if self.qct_dda_boost_applied else 'No'}",
            f"  Eligible basis       : ${self.eligible_basis:,.0f}",
            f"  Boosted basis        : ${self.boosted_basis:,.0f}",
            f"  Applicable fraction  : {self.applicable_fraction:.2%}",
            f"  Qualified basis      : ${self.qualified_basis:,.0f}",
            f"  Annual credit        : ${self.annual_credit:,.0f}",
            f"  10-year credits      : ${self.total_credits_10yr:,.0f}",
        ]
        return "\n".join(lines)


@dataclass
class RecaptureEvent:
    """Describes a recapture event when compliance is violated."""
    year: int
    cumulative_credits_taken: float
    recapture_fraction: float
    recapture_amount: float
    interest_penalty: float
    total_liability: float

    def summary(self) -> str:
        return (
            f"Recapture in year {self.year}: "
            f"${self.recapture_amount:,.0f} + ${self.interest_penalty:,.0f} interest "
            f"= ${self.total_liability:,.0f} total liability"
        )
