"""
Investor-side calculations: IRR, GP/LP split, credit delivery schedule.
"""
from __future__ import annotations

from typing import List, Tuple


def _npv(rate: float, cash_flows: List[float]) -> float:
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))


def _npv_derivative(rate: float, cash_flows: List[float]) -> float:
    return sum(-t * cf / (1 + rate) ** (t + 1) for t, cf in enumerate(cash_flows))


def investor_irr(cash_flows: List[float], max_iter: int = 1000, tol: float = 1e-8) -> float:
    """Compute IRR via Newton-Raphson iteration.

    Parameters
    ----------
    cash_flows:
        Annual cash flows starting at year 0 (negative = outflow).
        First entry is typically the equity investment (negative).
    max_iter:
        Maximum Newton-Raphson iterations before raising.
    tol:
        Convergence tolerance on NPV.

    Returns
    -------
    IRR as a decimal (e.g. 0.08 for 8%).
    """
    if not cash_flows:
        raise ValueError("cash_flows must not be empty")

    # Validate: need at least one sign change
    positives = any(cf > 0 for cf in cash_flows)
    negatives = any(cf < 0 for cf in cash_flows)
    if not (positives and negatives):
        raise ValueError("cash_flows must contain both positive and negative values")

    rate = 0.10  # initial guess
    for _ in range(max_iter):
        npv = _npv(rate, cash_flows)
        deriv = _npv_derivative(rate, cash_flows)
        if abs(deriv) < 1e-12:
            break
        new_rate = rate - npv / deriv
        if abs(new_rate - rate) < tol:
            return new_rate
        rate = new_rate
    return rate


def gp_lp_split(
    total_equity: float,
    lp_pct: float = 0.9999,
) -> Tuple[float, float]:
    """Split equity between GP and LP.

    Standard LIHTC structures place ~99.99% of economic interest with the LP
    (tax-credit investor) and ~0.01% with the GP (developer/sponsor).

    Returns
    -------
    (gp_equity, lp_equity) in dollars.
    """
    if not 0 < lp_pct < 1:
        raise ValueError("lp_pct must be in (0, 1)")
    lp = total_equity * lp_pct
    gp = total_equity * (1 - lp_pct)
    return gp, lp


def credit_delivery_schedule(
    annual_credit: float,
    delivery_years: int = 10,
) -> List[float]:
    """Return year-by-year credit delivery amounts.

    Parameters
    ----------
    annual_credit:
        Annual credit amount in dollars.
    delivery_years:
        Number of years credits are delivered (default 10).
    """
    return [annual_credit] * delivery_years


def build_investor_cash_flows(
    equity_investment: float,
    annual_credit: float,
    residual_value: float = 0.0,
    delivery_years: int = 10,
) -> List[float]:
    """Construct an investor cash-flow vector for IRR computation.

    Year 0: -equity_investment (outflow)
    Years 1-10: annual_credit (credit benefits as cash equivalent)
    Year 10: +residual_value (exit / residual interest)
    """
    flows: List[float] = [-equity_investment]
    for yr in range(1, delivery_years + 1):
        cf = annual_credit
        if yr == delivery_years:
            cf += residual_value
        flows.append(cf)
    return flows
