"""
Year-by-year compliance tracking for the 15-year LIHTC compliance period.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional

from lihtccalc.data.schema import COMPLIANCE_PERIOD_YEARS, LIHTCDeal


@dataclass
class ComplianceYear:
    """Snapshot of a single compliance year."""
    year: int
    calendar_year: int
    total_units: int
    low_income_units: int
    unit_fraction: float
    required_fraction: float
    in_compliance: bool
    ami_verified: bool
    notes: str = ""


@dataclass
class ComplianceTracker:
    """Tracks set-aside and AMI compliance year-by-year over the 15-year period.

    Parameters
    ----------
    deal:
        The LIHTCDeal being tracked.
    """
    deal: LIHTCDeal
    _history: List[ComplianceYear] = field(default_factory=list, init=False)

    @property
    def placed_in_service_year(self) -> int:
        return self.deal.placed_in_service_date.year

    @property
    def compliance_end_year(self) -> int:
        return self.placed_in_service_year + COMPLIANCE_PERIOD_YEARS - 1

    def track_year(
        self,
        year: int,
        low_income_units: int,
        total_units: Optional[int] = None,
        ami_verified: bool = True,
        notes: str = "",
    ) -> ComplianceYear:
        """Record compliance status for a given year (1-indexed within period).

        Parameters
        ----------
        year:
            Compliance period year (1 through 15).
        low_income_units:
            Number of low-income units occupied/available in this year.
        total_units:
            Total units (defaults to deal.total_units).
        ami_verified:
            Whether all low-income tenants have AMI certifications on file.
        """
        if not 1 <= year <= COMPLIANCE_PERIOD_YEARS:
            raise ValueError(f"year must be 1–{COMPLIANCE_PERIOD_YEARS}")

        total = total_units if total_units is not None else self.deal.total_units
        unit_fraction = low_income_units / total if total > 0 else 0.0
        in_compliance = unit_fraction >= self.deal.low_income_set_aside_pct and ami_verified

        cy = ComplianceYear(
            year=year,
            calendar_year=self.placed_in_service_year + year - 1,
            total_units=total,
            low_income_units=low_income_units,
            unit_fraction=unit_fraction,
            required_fraction=self.deal.low_income_set_aside_pct,
            in_compliance=in_compliance,
            ami_verified=ami_verified,
            notes=notes,
        )
        self._history.append(cy)
        return cy

    def set_aside_compliance(self, year: int) -> bool:
        """Return True if the project met its set-aside requirement in the given year."""
        record = self._get_year(year)
        if record is None:
            raise KeyError(f"Year {year} has not been tracked yet")
        return record.unit_fraction >= record.required_fraction

    def ami_verification(self, household_income: float, ami: float, limit_pct: float = 0.60) -> bool:
        """Return True if household qualifies under the AMI limit.

        Parameters
        ----------
        household_income:
            Gross annual household income in dollars.
        ami:
            Area Median Income for the relevant household size and geography.
        limit_pct:
            AMI threshold (0.60 for 60% AMI; 0.50 for 50% AMI).
        """
        return household_income <= ami * limit_pct

    def full_compliance_report(self) -> List[Dict]:
        """Return the full compliance history as a list of dicts."""
        return [
            {
                "year": cy.year,
                "calendar_year": cy.calendar_year,
                "low_income_units": cy.low_income_units,
                "total_units": cy.total_units,
                "unit_fraction": round(cy.unit_fraction, 4),
                "required_fraction": cy.required_fraction,
                "in_compliance": cy.in_compliance,
                "ami_verified": cy.ami_verified,
            }
            for cy in self._history
        ]

    def any_violation(self) -> bool:
        """True if any tracked year is out of compliance."""
        return any(not cy.in_compliance for cy in self._history)

    def violation_years(self) -> List[int]:
        """List of compliance-period years with violations."""
        return [cy.year for cy in self._history if not cy.in_compliance]

    def _get_year(self, year: int) -> Optional[ComplianceYear]:
        for cy in self._history:
            if cy.year == year:
                return cy
        return None

    def summary(self) -> str:
        total_tracked = len(self._history)
        violations = self.violation_years()
        lines = [
            f"=== Compliance Tracker: {self.deal.project_name} ===",
            f"  Placed in service    : {self.deal.placed_in_service_date}",
            f"  Compliance period    : {COMPLIANCE_PERIOD_YEARS} years",
            f"  Required set-aside   : {self.deal.low_income_set_aside_pct:.0%}",
            f"  Years tracked        : {total_tracked}",
            f"  Violations           : {len(violations)} "
            f"({'year(s): ' + str(violations) if violations else 'none'})",
        ]
        return "\n".join(lines)
