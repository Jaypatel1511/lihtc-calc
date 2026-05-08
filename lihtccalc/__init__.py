"""
lihtc-calc — Low-Income Housing Tax Credit Calculator
======================================================
Professional-grade LIHTC transaction modeling: qualified basis,
applicable fraction, 4% vs 9% credit, 10-year delivery, 15-year
compliance tracking, recapture, and investor IRR.
"""
from lihtccalc.data.schema import (
    APPLICABLE_PERCENTAGES,
    COMPLIANCE_PERIOD_YEARS,
    CREDIT_DELIVERY_YEARS,
    EXTENDED_USE_PERIOD,
    QCT_DDA_BOOST,
    RECAPTURE_SCHEDULE,
    CreditResult,
    LIHTCDeal,
    RecaptureEvent,
)
from lihtccalc.models.basis import (
    applicable_fraction,
    boosted_basis,
    eligible_basis,
    qualified_basis,
)
from lihtccalc.models.credits import (
    annual_credit,
    build_credit_result,
    credit_delivery_schedule,
    credit_price_to_equity,
    total_credits_10yr,
)
from lihtccalc.models.investor import (
    build_investor_cash_flows,
    credit_delivery_schedule as investor_credit_schedule,
    gp_lp_split,
    investor_irr,
)
from lihtccalc.compliance.tracker import ComplianceTracker
from lihtccalc.compliance.recapture import (
    accelerated_credits,
    bond_disposition,
    cumulative_credits_taken,
    recapture_amount,
)

__version__ = "0.1.0"
__author__ = "Jay Patel"

__all__ = [
    # Data
    "LIHTCDeal",
    "CreditResult",
    "RecaptureEvent",
    # Constants
    "APPLICABLE_PERCENTAGES",
    "QCT_DDA_BOOST",
    "COMPLIANCE_PERIOD_YEARS",
    "EXTENDED_USE_PERIOD",
    "CREDIT_DELIVERY_YEARS",
    "RECAPTURE_SCHEDULE",
    # Basis
    "eligible_basis",
    "boosted_basis",
    "applicable_fraction",
    "qualified_basis",
    # Credits
    "annual_credit",
    "total_credits_10yr",
    "credit_price_to_equity",
    "credit_delivery_schedule",
    "build_credit_result",
    # Investor
    "investor_irr",
    "gp_lp_split",
    "build_investor_cash_flows",
    "investor_credit_schedule",
    # Compliance
    "ComplianceTracker",
    "recapture_amount",
    "accelerated_credits",
    "bond_disposition",
    "cumulative_credits_taken",
]
