"""Tests for ComplianceTracker — set-aside, AMI verification, year tracking."""
import pytest
from datetime import date
from lihtccalc.compliance.tracker import ComplianceTracker
from lihtccalc.data.schema import COMPLIANCE_PERIOD_YEARS


class TestComplianceTrackerSetup:
    def test_placed_in_service_year(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.placed_in_service_year == 2024

    def test_compliance_end_year(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.compliance_end_year == 2024 + COMPLIANCE_PERIOD_YEARS - 1

    def test_initial_history_empty(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.full_compliance_report() == []


class TestTrackYear:
    def test_full_compliance_year(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        cy = tracker.track_year(1, low_income_units=100, total_units=100)
        assert cy.in_compliance is True

    def test_insufficient_units_violation(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        # Required 40%, only 30% low-income → violation
        cy = tracker.track_year(1, low_income_units=30, total_units=100)
        assert cy.in_compliance is False

    def test_ami_failure_causes_violation(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        cy = tracker.track_year(1, low_income_units=100, total_units=100, ami_verified=False)
        assert cy.in_compliance is False

    def test_year_out_of_range(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        with pytest.raises(ValueError):
            tracker.track_year(0, low_income_units=100)

    def test_year_16_out_of_range(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        with pytest.raises(ValueError):
            tracker.track_year(16, low_income_units=100)

    def test_calendar_year_mapping(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        cy = tracker.track_year(3, low_income_units=100, total_units=100)
        assert cy.calendar_year == 2026


class TestSetAsideCompliance:
    def test_passing_year(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        tracker.track_year(1, low_income_units=100, total_units=100)
        assert tracker.set_aside_compliance(1) is True

    def test_failing_year(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        tracker.track_year(1, low_income_units=20, total_units=100)
        assert tracker.set_aside_compliance(1) is False

    def test_untracked_year_raises(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        with pytest.raises(KeyError):
            tracker.set_aside_compliance(5)

    def test_boundary_exactly_40pct(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        tracker.track_year(1, low_income_units=40, total_units=100)
        assert tracker.set_aside_compliance(1) is True


class TestAMIVerification:
    def test_qualifies_under_60pct(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.ami_verification(30_000, ami=60_000, limit_pct=0.60) is True

    def test_disqualifies_over_60pct(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.ami_verification(45_000, ami=60_000, limit_pct=0.60) is False

    def test_exactly_at_limit(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.ami_verification(36_000, ami=60_000, limit_pct=0.60) is True

    def test_50pct_limit(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert tracker.ami_verification(25_000, ami=60_000, limit_pct=0.50) is True
        assert tracker.ami_verification(35_000, ami=60_000, limit_pct=0.50) is False


class TestViolationDetection:
    def test_no_violations(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        for yr in range(1, 6):
            tracker.track_year(yr, low_income_units=100, total_units=100)
        assert tracker.any_violation() is False
        assert tracker.violation_years() == []

    def test_single_violation_detected(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        tracker.track_year(1, low_income_units=100, total_units=100)
        tracker.track_year(2, low_income_units=10, total_units=100)   # violation
        tracker.track_year(3, low_income_units=100, total_units=100)
        assert tracker.any_violation() is True
        assert tracker.violation_years() == [2]

    def test_summary_contains_project_name(self, deal_9pct):
        tracker = ComplianceTracker(deal=deal_9pct)
        assert deal_9pct.project_name in tracker.summary()
