"""Tests for recapture calculations."""
import pytest
from lihtccalc.compliance.recapture import (
    accelerated_credits,
    bond_disposition,
    cumulative_credits_taken,
    recapture_amount,
)
from lihtccalc.data.schema import (
    COMPLIANCE_PERIOD_YEARS,
    CREDIT_DELIVERY_YEARS,
    RECAPTURE_SCHEDULE,
)
from lihtccalc.models.credits import annual_credit


class TestCumulativeCredits:
    def test_year1(self, deal_9pct):
        assert cumulative_credits_taken(deal_9pct, 1) == pytest.approx(annual_credit(deal_9pct))

    def test_year10(self, deal_9pct):
        assert cumulative_credits_taken(deal_9pct, 10) == pytest.approx(annual_credit(deal_9pct) * 10)

    def test_year11_capped_at_10_years(self, deal_9pct):
        # Credits are only delivered for 10 years
        assert cumulative_credits_taken(deal_9pct, 11) == pytest.approx(annual_credit(deal_9pct) * 10)

    def test_year15_capped_at_10_years(self, deal_9pct):
        assert cumulative_credits_taken(deal_9pct, 15) == pytest.approx(annual_credit(deal_9pct) * 10)


class TestRecaptureSchedule:
    def test_year1_full_fraction(self):
        # Year 1: 14/15 of credits at risk
        assert RECAPTURE_SCHEDULE[1] == pytest.approx(14 / 15)

    def test_year15_zero_fraction(self):
        # End of compliance period: no recapture risk
        assert RECAPTURE_SCHEDULE[15] == pytest.approx(0.0)

    def test_decreasing_schedule(self):
        for yr in range(1, COMPLIANCE_PERIOD_YEARS):
            assert RECAPTURE_SCHEDULE[yr] > RECAPTURE_SCHEDULE[yr + 1]


class TestRecaptureAmount:
    def test_year1_event(self, deal_9pct):
        event = recapture_amount(deal_9pct, 1)
        assert event.year == 1
        assert event.recapture_amount > 0
        assert event.interest_penalty == pytest.approx(0)   # 0 years elapsed

    def test_year5_event(self, deal_9pct):
        event = recapture_amount(deal_9pct, 5)
        assert event.year == 5
        assert event.total_liability > event.recapture_amount  # interest added

    def test_total_liability_includes_interest(self, deal_9pct):
        event = recapture_amount(deal_9pct, 8)
        assert event.total_liability == pytest.approx(
            event.recapture_amount + event.interest_penalty
        )

    def test_later_year_lower_recapture_fraction(self, deal_9pct):
        e5 = recapture_amount(deal_9pct, 5)
        e10 = recapture_amount(deal_9pct, 10)
        assert e5.recapture_fraction > e10.recapture_fraction

    def test_invalid_year_zero(self, deal_9pct):
        with pytest.raises(ValueError):
            recapture_amount(deal_9pct, 0)

    def test_invalid_year_16(self, deal_9pct):
        with pytest.raises(ValueError):
            recapture_amount(deal_9pct, 16)

    def test_summary_string(self, deal_9pct):
        event = recapture_amount(deal_9pct, 5)
        summary = event.summary()
        assert "year 5" in summary


class TestAcceleratedCredits:
    def test_length_is_15(self, deal_9pct):
        sched = accelerated_credits(deal_9pct)
        assert len(sched) == COMPLIANCE_PERIOD_YEARS

    def test_peaks_in_midperiod(self, deal_9pct):
        sched = accelerated_credits(deal_9pct)
        # At-risk credits = cumulative × recapture_fraction: rises then falls.
        # Peak is around year 7–8 (quadratic in yr for yr ≤ 10).
        # Year 1 (idx 0) should be less than year 8 (idx 7).
        assert sched[0] < sched[7]
        # And it must reach zero at year 15 (idx 14).
        assert sched[14] == pytest.approx(0.0)

    def test_last_year_near_zero(self, deal_9pct):
        sched = accelerated_credits(deal_9pct)
        assert sched[-1] == pytest.approx(0.0)


class TestBondDisposition:
    def test_early_year_no_exchange(self, deal_9pct):
        result = bond_disposition(deal_9pct, 1)
        assert result["qualified_exchange_exception_available"] is False

    def test_year3_exchange_available(self, deal_9pct):
        result = bond_disposition(deal_9pct, 3)
        assert result["qualified_exchange_exception_available"] is True

    def test_contains_project_name(self, deal_9pct):
        result = bond_disposition(deal_9pct, 5)
        assert result["project_name"] == deal_9pct.project_name

    def test_recapture_event_present(self, deal_9pct):
        result = bond_disposition(deal_9pct, 5)
        assert result["recapture_event"].year == 5
