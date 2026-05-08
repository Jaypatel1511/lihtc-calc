"""
Credit recapture calculations for compliance violations (IRC §42(j)).
"""
from __future__ import annotations

from typing import List

from lihtccalc.data.schema import (
    COMPLIANCE_PERIOD_YEARS,
    CREDIT_DELIVERY_YEARS,
    RECAPTURE_INTEREST_RATE,
    RECAPTURE_SCHEDULE,
    LIHTCDeal,
    RecaptureEvent,
)
from lihtccalc.models.credits import annual_credit


def cumulative_credits_taken(deal: LIHTCDeal, through_year: int) -> float:
    """Total credits the investor has claimed through a given compliance year.

    Credits are delivered over 10 years; compliance period is 15 years.
    """
    credit_years = min(through_year, CREDIT_DELIVERY_YEARS)
    return annual_credit(deal) * credit_years


def recapture_amount(deal: LIHTCDeal, violation_year: int) -> RecaptureEvent:
    """Calculate recapture liability when compliance is broken in a given year.

    IRC §42(j): the recapture amount equals the accelerated portion of
    previously taken credits multiplied by the recapture fraction for that year,
    plus an interest charge at the applicable federal rate.

    Parameters
    ----------
    deal:
        The LIHTCDeal in question.
    violation_year:
        Year within the 15-year compliance period (1–15) when violation occurs.

    Returns
    -------
    RecaptureEvent with full recapture math.
    """
    if not 1 <= violation_year <= COMPLIANCE_PERIOD_YEARS:
        raise ValueError(f"violation_year must be 1–{COMPLIANCE_PERIOD_YEARS}")

    credits_taken = cumulative_credits_taken(deal, violation_year)
    recapture_frac = RECAPTURE_SCHEDULE[violation_year]
    base_recapture = credits_taken * recapture_frac

    # Interest accrues on the recapture amount from the mid-point of prior years
    years_elapsed = violation_year - 1
    interest_penalty = base_recapture * RECAPTURE_INTEREST_RATE * years_elapsed

    return RecaptureEvent(
        year=violation_year,
        cumulative_credits_taken=credits_taken,
        recapture_fraction=recapture_frac,
        recapture_amount=base_recapture,
        interest_penalty=interest_penalty,
        total_liability=base_recapture + interest_penalty,
    )


def accelerated_credits(deal: LIHTCDeal) -> List[float]:
    """Return the year-by-year accelerated credits at risk of recapture.

    In each year of the compliance period the investor has a declining amount
    of credits still subject to recapture.
    """
    results = []
    for yr in range(1, COMPLIANCE_PERIOD_YEARS + 1):
        credits = cumulative_credits_taken(deal, yr)
        at_risk = credits * RECAPTURE_SCHEDULE[yr]
        results.append(round(at_risk, 2))
    return results


def bond_disposition(deal: LIHTCDeal, disposition_year: int) -> dict:
    """Summarise the impact of a bond disposition / ownership transfer.

    A bond disposition that is not an approved exception under IRC §42(j)(6)
    triggers recapture.  Returns a dict with recapture details and whether a
    qualified-exchange exception may apply.

    Parameters
    ----------
    disposition_year:
        Compliance-period year of the disposition (1–15).
    """
    event = recapture_amount(deal, disposition_year)
    qualified_exchange_available = disposition_year >= 3

    return {
        "project_name": deal.project_name,
        "disposition_year": disposition_year,
        "recapture_event": event,
        "qualified_exchange_exception_available": qualified_exchange_available,
        "recommendation": (
            "Consider IRC §42(j)(6) qualified-exchange to avoid recapture"
            if qualified_exchange_available
            else "No qualified-exchange exception available in year 1–2"
        ),
    }
