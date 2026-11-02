"""Core mathematical modeling formulas for rent vs. buy financial decision analysis.

All formulas strictly correspond to the mathematical derivations in docs/explanations/.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class AmortizationMonth:
    """Represents the financial state of a mortgage at discrete month k."""
    month: int                   # k: Discrete month index (1 to n)
    payment: float               # M: Total monthly payment (Principal + Interest)
    interest_payment: float      # I_k: Unrecoverable interest paid to lender
    principal_payment: float     # p_k: Equity-building debt reduction
    remaining_balance: float     # B_k: Outstanding principal balance at month-end
    cumulative_interest: float   # Sum of I_j for j in 1..k
    cumulative_principal: float  # Sum of p_j for j in 1..k


def monthly_rate(annual_rate: float) -> float:
    """Calculates effective monthly interest rate from nominal annual note rate.
    
    Formula: r = r_a / 12
    """
    return annual_rate / 12.0


def calculate_monthly_payment(principal: float, annual_rate: float, months: int = 360) -> float:
    """Calculates constant monthly mortgage payment (Principal + Interest).
    
    Formula:
        M = P * [r * (1 + r)^n] / [(1 + r)^n - 1]
    
    In the limiting case where r -> 0:
        M = P / n
    """
    if principal <= 0 or months <= 0:
        return 0.0
    
    r = monthly_rate(annual_rate)
    if r == 0:
        return principal / months
    
    factor = (1.0 + r) ** months
    return principal * (r * factor) / (factor - 1.0)


def calculate_interest_payment(prior_balance: float, monthly_rate_val: float) -> float:
    """Calculates interest portion of payment at month k based on prior balance.
    
    Formula: I_k = r * B_{k-1}
    """
    return prior_balance * monthly_rate_val


def calculate_principal_payment(monthly_pmt: float, interest_pmt: float) -> float:
    """Calculates principal reduction portion of payment at month k.
    
    Formula: p_k = M - I_k
    """
    return monthly_pmt - interest_pmt


def calculate_remaining_balance(
    monthly_pmt: float, monthly_rate_val: float, remaining_months: int
) -> float:
    """Calculates remaining principal balance prospectively from remaining payments.
    
    Formula: B_k = M * [1 - (1 + r)^(-(n - k))] / r
    """
    if remaining_months <= 0:
        return 0.0
    if monthly_rate_val == 0:
        return monthly_pmt * remaining_months
    
    return monthly_pmt * (1.0 - (1.0 + monthly_rate_val) ** (-remaining_months)) / monthly_rate_val


def generate_amortization_schedule(
    principal: float, annual_rate: float, months: int = 360
) -> List[AmortizationMonth]:
    """Generates the discrete month-by-month amortization schedule for 1..n.
    
    Tracks periodic payment split (I_k, p_k), remaining balance B_k,
    and cumulative totals.
    """
    if principal <= 0 or months <= 0:
        return []
    
    m_payment = calculate_monthly_payment(principal, annual_rate, months)
    r = monthly_rate(annual_rate)
    
    schedule: List[AmortizationMonth] = []
    current_balance = principal
    cum_interest = 0.0
    cum_principal = 0.0
    
    for k in range(1, months + 1):
        interest_k = calculate_interest_payment(current_balance, r)
        principal_k = calculate_principal_payment(m_payment, interest_k)
        
        # Guard against minor floating point rounding in the final month
        if k == months or principal_k > current_balance:
            principal_k = current_balance
            interest_k = m_payment - principal_k
            current_balance = 0.0
        else:
            current_balance -= principal_k
        
        cum_interest += interest_k
        cum_principal += principal_k
        
        schedule.append(
            AmortizationMonth(
                month=k,
                payment=m_payment,
                interest_payment=interest_k,
                principal_payment=principal_k,
                remaining_balance=current_balance,
                cumulative_interest=cum_interest,
                cumulative_principal=cum_principal,
            )
        )
        
    return schedule


if __name__ == "__main__":
    # Quick self-test for $800k at 6.5% for 30 years
    test_p = 800_000
    test_ra = 0.065
    test_months = 360
    
    pmt = calculate_monthly_payment(test_p, test_ra, test_months)
    sched = generate_amortization_schedule(test_p, test_ra, test_months)
    
    print(f"Loan Principal: ${test_p:,.2f}")
    print(f"Annual Note Rate: {test_ra:.2%}")
    print(f"Monthly Payment (M): ${pmt:,.2f}")
    print(f"Month 1: Interest=${sched[0].interest_payment:,.2f}, Principal=${sched[0].principal_payment:,.2f}")
    print(f"Month 180: Interest=${sched[179].interest_payment:,.2f}, Principal=${sched[179].principal_payment:,.2f}")
    print(f"Month 360: Remaining Balance=${sched[-1].remaining_balance:,.2f}")
    print(f"Total Interest Paid over 30 yrs: ${sched[-1].cumulative_interest:,.2f}")
