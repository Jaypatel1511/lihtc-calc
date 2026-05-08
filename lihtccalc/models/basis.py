"""
Eligible basis, qualified basis, and applicable fraction calculations (IRC §42).
"""
from __future__ import annotations

from lihtccalc.data.schema import LIHTCDeal, QCT_DDA_BOOST


def eligible_basis(deal: LIHTCDeal) -> float:
    """Eligible basis = total_dev_cost × eligible_basis_adjustment.

    The eligible basis excludes land, commercial space, costs financed by
    federal grants, and other non-qualifying expenditures captured in the
    adjustment factor.
    """
    return deal.total_dev_cost * deal.eligible_basis_adjustment


def applicable_fraction(deal: LIHTCDeal) -> float:
    """Applicable fraction = lower of unit fraction and floor-area fraction.

    IRC §42(c)(1)(B): the applicable fraction is the smaller of the
    unit fraction or the floor-area fraction.
    """
    return min(deal.applicable_fraction_units, deal.applicable_fraction_floor_area)


def boosted_basis(deal: LIHTCDeal) -> float:
    """Eligible basis multiplied by 130% QCT/DDA boost when applicable.

    IRC §42(d)(5)(B): projects located in a QCT or DDA may increase their
    eligible basis by up to 130% at the allocating agency's discretion.
    """
    eb = eligible_basis(deal)
    return eb * QCT_DDA_BOOST if deal.qct_or_dda else eb


def qualified_basis(deal: LIHTCDeal) -> float:
    """Qualified basis = boosted eligible basis × applicable fraction.

    IRC §42(c)(1): the qualified basis is the portion of eligible basis
    attributable to low-income units.
    """
    return boosted_basis(deal) * applicable_fraction(deal)
