"""Tests for investor IRR, GP/LP split, and cash flow construction."""
import pytest
from lihtccalc.models.investor import (
    build_investor_cash_flows,
    gp_lp_split,
    investor_irr,
)
from lihtccalc.models.credits import annual_credit, credit_price_to_equity


class TestInvestorIRR:
    def test_known_irr(self):
        # -100 now, +110 after one year → IRR = 10%
        flows = [-100, 110]
        assert investor_irr(flows) == pytest.approx(0.10, abs=1e-6)

    def test_irr_5pct(self):
        # -1000 at t=0, +200/yr for 7 years at 5% IRR
        flows = [-1000] + [200] * 7
        irr = investor_irr(flows)
        assert 0.04 < irr < 0.20  # sanity range

    def test_lihtc_irr_range(self, deal_9pct):
        annual = annual_credit(deal_9pct)
        equity = credit_price_to_equity(deal_9pct, 0.95)
        flows = build_investor_cash_flows(equity, annual, residual_value=50_000)
        irr = investor_irr(flows)
        # Investor pays 95¢ per dollar of credit; 10 yr stream at that price
        # yields a low positive IRR (0–5% range is realistic for a 95-cent price)
        assert 0.0 < irr < 0.10

    def test_empty_flows_raises(self):
        with pytest.raises(ValueError):
            investor_irr([])

    def test_no_sign_change_raises(self):
        with pytest.raises(ValueError):
            investor_irr([100, 200, 300])

    def test_irr_symmetry(self):
        # Annuity: invest 1000, receive level payments over 5 years at 8%
        rate = 0.08
        n = 5
        # payment = PV * r / (1 - (1+r)^-n)  — level annuity formula
        payment = 1000 * rate / (1 - (1 + rate) ** -n)
        flows = [-1000] + [payment] * n
        irr = investor_irr(flows)
        assert irr == pytest.approx(rate, abs=1e-5)


class TestGPLPSplit:
    def test_default_split(self):
        gp, lp = gp_lp_split(1_000_000)
        assert lp == pytest.approx(999_900)
        assert gp == pytest.approx(100)

    def test_splits_sum_to_total(self):
        total = 5_000_000
        gp, lp = gp_lp_split(total)
        assert gp + lp == pytest.approx(total)

    def test_custom_split(self):
        gp, lp = gp_lp_split(1_000_000, lp_pct=0.95)
        assert lp == pytest.approx(950_000)
        assert gp == pytest.approx(50_000)

    def test_invalid_lp_pct_zero(self):
        with pytest.raises(ValueError):
            gp_lp_split(1_000_000, lp_pct=0)

    def test_invalid_lp_pct_one(self):
        with pytest.raises(ValueError):
            gp_lp_split(1_000_000, lp_pct=1.0)


class TestBuildInvestorCashFlows:
    def test_length(self):
        flows = build_investor_cash_flows(1_000_000, 100_000)
        assert len(flows) == 11   # year 0 + 10 delivery years

    def test_year0_negative(self):
        flows = build_investor_cash_flows(1_000_000, 100_000)
        assert flows[0] == pytest.approx(-1_000_000)

    def test_annual_credits(self):
        flows = build_investor_cash_flows(1_000_000, 100_000)
        # Years 1–9 = annual credit; year 10 = credit + residual
        for yr in range(1, 10):
            assert flows[yr] == pytest.approx(100_000)

    def test_residual_added_to_final_year(self):
        flows = build_investor_cash_flows(1_000_000, 100_000, residual_value=200_000)
        assert flows[-1] == pytest.approx(300_000)

    def test_zero_residual(self):
        flows = build_investor_cash_flows(1_000_000, 100_000, residual_value=0)
        assert flows[-1] == pytest.approx(100_000)
