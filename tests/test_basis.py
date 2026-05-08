"""Tests for basis calculations (eligible, boosted, qualified, applicable fraction)."""
import pytest
from lihtccalc.models.basis import (
    applicable_fraction,
    boosted_basis,
    eligible_basis,
    qualified_basis,
)
from lihtccalc.data.schema import QCT_DDA_BOOST


class TestEligibleBasis:
    def test_basic_calculation(self, deal_9pct):
        assert eligible_basis(deal_9pct) == pytest.approx(8_000_000)

    def test_4pct_deal(self, deal_4pct):
        assert eligible_basis(deal_4pct) == pytest.approx(11_250_000)

    def test_full_adjustment(self, deal_9pct):
        # If adjustment = 1.0, eligible basis == total dev cost
        deal_9pct.eligible_basis_adjustment = 1.0
        assert eligible_basis(deal_9pct) == pytest.approx(deal_9pct.total_dev_cost)

    def test_partial_adjustment(self, deal_9pct_qct):
        expected = 12_000_000 * 0.82
        assert eligible_basis(deal_9pct_qct) == pytest.approx(expected)


class TestApplicableFraction:
    def test_unit_fraction_binding(self, deal_9pct):
        # Both fractions are 1.0 — result is 1.0
        assert applicable_fraction(deal_9pct) == pytest.approx(1.0)

    def test_floor_area_binding(self, deal_mixed_use):
        # Floor area fraction (0.70) < unit fraction (0.80)
        assert applicable_fraction(deal_mixed_use) == pytest.approx(0.70)

    def test_4pct_floor_area_binding(self, deal_4pct):
        # Floor area 0.88 < units 0.90 → floor area is binding
        assert applicable_fraction(deal_4pct) == pytest.approx(0.88)

    def test_equal_fractions(self, deal_9pct):
        deal_9pct.applicable_fraction_units = 0.95
        deal_9pct.applicable_fraction_floor_area = 0.95
        assert applicable_fraction(deal_9pct) == pytest.approx(0.95)

    def test_qct_deal_fraction(self, deal_9pct_qct):
        # Floor area 0.93 < units 0.95 → floor area is binding
        assert applicable_fraction(deal_9pct_qct) == pytest.approx(0.93)


class TestBoostedBasis:
    def test_no_boost_non_qct(self, deal_9pct):
        assert boosted_basis(deal_9pct) == pytest.approx(eligible_basis(deal_9pct))

    def test_qct_boost_applied(self, deal_9pct_qct):
        eb = eligible_basis(deal_9pct_qct)
        expected = eb * QCT_DDA_BOOST
        assert boosted_basis(deal_9pct_qct) == pytest.approx(expected)

    def test_boost_is_30_percent(self, deal_9pct_qct):
        eb = eligible_basis(deal_9pct_qct)
        bb = boosted_basis(deal_9pct_qct)
        assert bb / eb == pytest.approx(1.30)

    def test_no_boost_4pct(self, deal_4pct):
        assert boosted_basis(deal_4pct) == pytest.approx(eligible_basis(deal_4pct))


class TestQualifiedBasis:
    def test_9pct_100pct_affordable(self, deal_9pct):
        # 100% applicable fraction → qualified basis = eligible basis
        assert qualified_basis(deal_9pct) == pytest.approx(8_000_000)

    def test_4pct_deal(self, deal_4pct):
        expected = eligible_basis(deal_4pct) * applicable_fraction(deal_4pct)
        assert qualified_basis(deal_4pct) == pytest.approx(expected)

    def test_qct_qualified_basis(self, deal_9pct_qct):
        bb = boosted_basis(deal_9pct_qct)
        af = applicable_fraction(deal_9pct_qct)
        assert qualified_basis(deal_9pct_qct) == pytest.approx(bb * af)

    def test_mixed_use_qualified_basis(self, deal_mixed_use):
        # qualified basis = eligible_basis * floor_area_fraction (binding)
        expected = eligible_basis(deal_mixed_use) * 0.70
        assert qualified_basis(deal_mixed_use) == pytest.approx(expected)

    def test_qct_boost_increases_qualified_basis(self, deal_9pct, deal_9pct_qct):
        # Comparable deals: QCT version should have higher qualified basis
        # (different deals, just verify QCT one is > its non-boosted equivalent)
        qb_qct = qualified_basis(deal_9pct_qct)
        eb_qct = eligible_basis(deal_9pct_qct)
        af_qct = applicable_fraction(deal_9pct_qct)
        assert qb_qct > eb_qct * af_qct  # boosted > non-boosted
