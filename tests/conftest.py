"""Shared pytest fixtures for lihtc-calc tests."""
import pytest
from datetime import date
from lihtccalc.data.schema import LIHTCDeal


@pytest.fixture
def deal_9pct():
    """Standard 9% new-construction deal, no QCT/DDA, 100% affordable."""
    return LIHTCDeal(
        project_name="Riverside Apartments",
        total_dev_cost=10_000_000,
        eligible_basis_adjustment=0.80,      # 80% of TDC is eligible basis
        applicable_fraction_units=1.00,
        applicable_fraction_floor_area=1.00,
        credit_type="9pct",
        placed_in_service_date=date(2024, 1, 1),
        qct_or_dda=False,
        low_income_set_aside_pct=0.40,
        total_units=100,
        low_income_units=100,
    )


@pytest.fixture
def deal_4pct():
    """4% bond-financed deal, no QCT/DDA."""
    return LIHTCDeal(
        project_name="Gateway Lofts",
        total_dev_cost=15_000_000,
        eligible_basis_adjustment=0.75,
        applicable_fraction_units=0.90,
        applicable_fraction_floor_area=0.88,
        credit_type="4pct",
        placed_in_service_date=date(2023, 7, 1),
        qct_or_dda=False,
        low_income_set_aside_pct=0.40,
        total_units=120,
        low_income_units=108,
    )


@pytest.fixture
def deal_9pct_qct():
    """9% new-construction deal in a QCT — eligible for 130% basis boost."""
    return LIHTCDeal(
        project_name="Hillside Commons",
        total_dev_cost=12_000_000,
        eligible_basis_adjustment=0.82,
        applicable_fraction_units=0.95,
        applicable_fraction_floor_area=0.93,
        credit_type="9pct",
        placed_in_service_date=date(2024, 3, 15),
        qct_or_dda=True,
        low_income_set_aside_pct=0.40,
        total_units=80,
        low_income_units=76,
    )


@pytest.fixture
def deal_mixed_use():
    """Mixed-use deal where floor-area fraction is the binding constraint."""
    return LIHTCDeal(
        project_name="Main Street Mixed",
        total_dev_cost=20_000_000,
        eligible_basis_adjustment=0.60,    # commercial space reduces eligible basis
        applicable_fraction_units=0.80,
        applicable_fraction_floor_area=0.70,   # floor area is lower → binding
        credit_type="9pct",
        placed_in_service_date=date(2024, 6, 1),
        qct_or_dda=False,
        low_income_set_aside_pct=0.40,
        total_units=50,
        low_income_units=40,
    )
