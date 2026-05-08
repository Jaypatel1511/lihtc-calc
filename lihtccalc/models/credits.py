"""
Annual credit, 10-year credit stream, and equity calculations (IRC §42).
"""
from __future__ import annotations

from typing import List

from lihtccalc.data.schema import (
    APPLICABLE_PERCENTAGES,
    CREDIT_DELIVERY_YEARS,
    CreditResult,
    LIHTCDeal,
)
from lihtccalc.models.basis import (
    applicable_fraction,
    boosted_basis,
    eligible_basis,
    qualified_basis,
)


def annual_credit(deal: LIHTCDeal) -> float:
    """Annual low-income housing tax credit.

    IRC §42(a): annual credit = qualified basis × applicable percentage.
    """
    rate = APPLICABLE_PERCENTAGES[deal.credit_type]
    return qualified_basis(deal) * rate


def total_credits_10yr(deal: LIHTCDeal) -> float:
    """Total credits over the 10-year credit period.

    IRC §42(f): credits are claimed over 10 consecutive taxable years.
    """
    return annual_credit(deal) * CREDIT_DELIVERY_YEARS


def credit_price_to_equity(deal: LIHTCDeal, credit_price: float) -> float:
    """Gross equity raised = 10-year credits × investor credit price.

    Parameters
    ----------
    credit_price:
        Price paid per dollar of credit (typically $0.85–$1.10 in 2024).
    """
    if credit_price <= 0:
        raise ValueError("credit_price must be positive")
    return total_credits_10yr(deal) * credit_price


def credit_delivery_schedule(deal: LIHTCDeal) -> List[float]:
    """Return the 10-year credit delivery schedule as a list of annual amounts.

    Year-1 credits may be partial if placed-in-service mid-year; this
    implementation assumes full-year placement for simplicity.
    """
    annual = annual_credit(deal)
    return [annual] * CREDIT_DELIVERY_YEARS


def build_credit_result(deal: LIHTCDeal) -> CreditResult:
    """Aggregate all basis and credit figures into a CreditResult."""
    return CreditResult(
        deal_name=deal.project_name,
        eligible_basis=eligible_basis(deal),
        boosted_basis=boosted_basis(deal),
        qualified_basis=qualified_basis(deal),
        applicable_fraction=applicable_fraction(deal),
        annual_credit=annual_credit(deal),
        total_credits_10yr=total_credits_10yr(deal),
        credit_type=deal.credit_type,
        qct_dda_boost_applied=deal.qct_or_dda,
    )
