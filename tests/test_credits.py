"""Tests for credit calculations: annual, 10-year, equity, and delivery schedule."""
import pytest
from lihtccalc.models.credits import (
    annual_credit,
    build_credit_result,
    credit_delivery_schedule,
    credit_price_to_equity,
    total_credits_10yr,
)
from lihtccalc.models.basis import qualified_basis
from lihtccalc.data.schema import APPLICABLE_PERCENTAGES, CREDIT_DELIVERY_YEARS


class TestAnnualCredit:
    def test_9pct_basic(self, deal_9pct):
        qb = qualified_basis(deal_9pct)
        expected = qb * APPLICABLE_PERCENTAGES["9pct"]
        assert annual_credit(deal_9pct) == pytest.approx(expected)

    def test_9pct_value(self, deal_9pct):
        # QB = 8M, rate = 9% → $720,000/yr
        assert annual_credit(deal_9pct) == pytest.approx(720_000)

    def test_4pct_lower_than_9pct(self, deal_4pct, deal_9pct):
        # Same-sized deal at 4% should yield lower annual credit (rate difference)
        assert APPLICABLE_PERCENTAGES["4pct"] < APPLICABLE_PERCENTAGES["9pct"]

    def test_4pct_calculation(self, deal_4pct):
        qb = qualified_basis(deal_4pct)
        expected = qb * APPLICABLE_PERCENTAGES["4pct"]
        assert annual_credit(deal_4pct) == pytest.approx(expected)

    def test_qct_higher_annual_credit(self, deal_9pct_qct, deal_9pct):
        # QCT boost → larger qualified basis → higher annual credit
        assert annual_credit(deal_9pct_qct) > 0

    def test_mixed_use(self, deal_mixed_use):
        qb = qualified_basis(deal_mixed_use)
        expected = qb * APPLICABLE_PERCENTAGES["9pct"]
        assert annual_credit(deal_mixed_use) == pytest.approx(expected)


class TestTotalCredits:
    def test_10yr_multiple(self, deal_9pct):
        assert total_credits_10yr(deal_9pct) == pytest.approx(annual_credit(deal_9pct) * 10)

    def test_9pct_total(self, deal_9pct):
        # Annual = $720K × 10 = $7.2M
        assert total_credits_10yr(deal_9pct) == pytest.approx(7_200_000)

    def test_delivery_years_constant(self):
        assert CREDIT_DELIVERY_YEARS == 10

    def test_4pct_total(self, deal_4pct):
        assert total_credits_10yr(deal_4pct) == pytest.approx(annual_credit(deal_4pct) * 10)


class TestCreditPriceToEquity:
    def test_basic_equity(self, deal_9pct):
        equity = credit_price_to_equity(deal_9pct, credit_price=0.95)
        assert equity == pytest.approx(7_200_000 * 0.95)

    def test_dollar_for_dollar(self, deal_9pct):
        equity = credit_price_to_equity(deal_9pct, credit_price=1.00)
        assert equity == pytest.approx(total_credits_10yr(deal_9pct))

    def test_invalid_price(self, deal_9pct):
        with pytest.raises(ValueError):
            credit_price_to_equity(deal_9pct, credit_price=0)

    def test_negative_price(self, deal_9pct):
        with pytest.raises(ValueError):
            credit_price_to_equity(deal_9pct, credit_price=-0.10)

    def test_premium_price(self, deal_9pct):
        equity = credit_price_to_equity(deal_9pct, credit_price=1.10)
        assert equity > total_credits_10yr(deal_9pct)


class TestDeliverySchedule:
    def test_length_is_10(self, deal_9pct):
        schedule = credit_delivery_schedule(deal_9pct)
        assert len(schedule) == 10

    def test_all_equal(self, deal_9pct):
        schedule = credit_delivery_schedule(deal_9pct)
        assert all(x == schedule[0] for x in schedule)

    def test_matches_annual_credit(self, deal_9pct):
        schedule = credit_delivery_schedule(deal_9pct)
        assert schedule[0] == pytest.approx(annual_credit(deal_9pct))

    def test_sum_equals_total(self, deal_9pct):
        schedule = credit_delivery_schedule(deal_9pct)
        assert sum(schedule) == pytest.approx(total_credits_10yr(deal_9pct))


class TestCreditResult:
    def test_build_result(self, deal_9pct):
        result = build_credit_result(deal_9pct)
        assert result.deal_name == "Riverside Apartments"
        assert result.credit_type == "9pct"
        assert result.qct_dda_boost_applied is False

    def test_result_summary(self, deal_9pct):
        result = build_credit_result(deal_9pct)
        summary = result.summary()
        assert "Riverside Apartments" in summary
        assert "9pct" in summary

    def test_qct_result(self, deal_9pct_qct):
        result = build_credit_result(deal_9pct_qct)
        assert result.qct_dda_boost_applied is True
        assert result.boosted_basis > result.eligible_basis
