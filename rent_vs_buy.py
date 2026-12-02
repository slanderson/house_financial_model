"""Core mathematical modeling formulas for rent vs. buy financial decision analysis.

All formulas strictly correspond to the mathematical derivations in docs/explanations/.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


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


@dataclass
class OwnershipInputs:
    """All input parameters for the expanded homeownership financial model."""
    purchase_price: float = 1_500_000.0          # V_0: Initial property purchase price
    down_payment_pct: float = 0.20               # d: Down payment fraction (e.g. 0.20 = 20%)
    closing_costs_pct: float = 0.02              # c_close: Upfront buyer closing costs as fraction of V_0
    annual_rate: float = 0.0675                  # r_a: Nominal annual mortgage note rate
    term_years: int = 30                         # Total contractual loan term in years
    home_appreciation_rate: float = 0.045        # g_v: Annual compound home price appreciation rate
    property_tax_rate: float = 0.012             # tau: California ad valorem tax rate (county + local bonds)
    annual_insurance: float = 1_800.0            # Ins_0: Base Year-1 homeowners insurance premium
    insurance_inflation_rate: float = 0.03       # g_ins: Annual inflation on insurance premiums
    monthly_hoa: float = 450.0                   # HOA_0: Base Year-1 monthly HOA dues
    hoa_inflation_rate: float = 0.035            # g_hoa: Annual escalation rate on HOA dues
    maintenance_pct: float = 0.0075              # m: Annual maintenance & CapEx reserve as fraction of home value
    pmi_rate: float = 0.0055                     # r_pmi: Annual PMI rate as fraction of initial loan (if d < 0.20)
    pmi_dropoff_ltv: float = 0.80                # LTV threshold where PMI terminates (default 80% per HPA)
    annual_overpayments: Dict[int, float] = field(default_factory=dict)  # Year y -> extra principal payment $X_y


@dataclass(frozen=True)
class MonthlyOwnershipState:
    """Complete discrete monthly state of the homeownership balance sheet and cash flows."""
    month: int                   # k: Discrete month index (1 to n)
    year: int                    # y: Calendar year index (1 to term_years)
    contractual_payment: float   # M: Standard required P&I payment (0 if loan fully extinguished)
    extra_principal: float       # x_k: Prepayment of principal in month k
    interest_payment: float      # I_k: Unrecoverable interest paid to lender
    scheduled_principal: float   # Principal portion from contractual payment
    total_principal_paid: float  # p_k: Total debt reduction in month k
    remaining_balance: float     # B_k: Outstanding loan debt balance at month-end
    pmi: float                   # Monthly PMI premium (0 if LTV <= 80% or d >= 20%)
    property_tax: float          # Monthly property tax under California Prop 13
    insurance: float             # Monthly homeowners insurance
    hoa: float                   # Monthly HOA dues
    maintenance: float           # Monthly maintenance reserve
    total_cash_outlay: float     # Total cash spent in month k (P&I + extra + taxes + ops)
    unrecoverable_cost: float    # Unrecoverable friction in month k (Interest + PMI + taxes + ops)
    home_market_value: float     # V_k: Fair market value of home
    assessed_value: float        # A_k: Prop 13 assessed value (capped at 2%/yr)
    home_equity: float           # Gross home equity: V_k - B_k
    cumulative_interest: float   # Sum of I_j for j in 1..k
    cumulative_principal: float  # Sum of p_j for j in 1..k
    cumulative_outlay: float     # Total cash outlay accumulated through month k
    cumulative_unrecoverable: float # Total unrecoverable costs accumulated through month k


@dataclass(frozen=True)
class AnnualOwnershipSummary:
    """Annual aggregation of monthly homeownership cash flows and year-end balance sheet."""
    year: int                    # y: Calendar year index (1 to term_years)
    total_cash_outlay: float     # Sum of monthly outlays during year y
    scheduled_principal: float   # Sum of scheduled contractual principal paid during year y
    extra_principal: float       # Sum of extra principal prepayments during year y
    total_principal_paid: float  # Total debt reduction during year y
    interest_payment: float      # Sum of mortgage interest paid during year y
    pmi: float                   # Sum of PMI paid during year y
    property_tax: float          # Sum of property tax paid during year y
    insurance: float             # Sum of homeowners insurance paid during year y
    hoa: float                   # Sum of HOA dues paid during year y
    maintenance: float           # Sum of maintenance reserves during year y
    unrecoverable_cost: float    # Sum of unrecoverable ownership friction during year y
    ending_balance: float        # Remaining mortgage debt at end of year y
    ending_home_value: float     # Fair market value at end of year y
    ending_assessed_value: float # Prop 13 assessed value at end of year y
    ending_home_equity: float    # Gross home equity (V_k - B_k) at end of year y


# --- Pure Mathematical Functions ---

def monthly_rate(annual_rate: float) -> float:
    """Calculates effective monthly interest rate from nominal annual note rate.
    
    Formula: r = r_a / 12
    """
    return annual_rate / 12.0


def calculate_down_payment(purchase_price: float, down_payment_pct: float) -> float:
    """Calculates nominal down payment dollars: D = d * V_0."""
    return purchase_price * down_payment_pct


def calculate_loan_principal(purchase_price: float, down_payment_pct: float) -> float:
    """Calculates initial borrowed loan principal: P = V_0 * (1 - d)."""
    return purchase_price * (1.0 - down_payment_pct)


def calculate_closing_costs(purchase_price: float, closing_costs_pct: float) -> float:
    """Calculates upfront buyer closing costs: C_close = c_close * V_0."""
    return purchase_price * closing_costs_pct


def calculate_initial_cash_outlay(
    purchase_price: float, down_payment_pct: float, closing_costs_pct: float
) -> float:
    """Calculates total liquid capital required on closing day: D + C_close."""
    return purchase_price * (down_payment_pct + closing_costs_pct)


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


def calculate_prop13_tax(initial_assessed_value: float, tax_rate: float, year_index: int) -> float:
    """Calculates California annual property tax under Proposition 13.
    
    Assessed value increases are legally capped at 2% per year:
        A_y = V_0 * (1 + 0.02)^y
        T_y = tau * A_y
    """
    assessed_value = initial_assessed_value * (1.02 ** year_index)
    return assessed_value * tax_rate


# --- Discrete Schedule Simulation Engines ---

def generate_amortization_schedule(
    principal: float, annual_rate: float, months: int = 360
) -> List[AmortizationMonth]:
    """Generates the baseline month-by-month amortization schedule for 1..n."""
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


def generate_ownership_schedule(inputs: OwnershipInputs) -> List[MonthlyOwnershipState]:
    """Generates the comprehensive month-by-month ownership cash flow and balance sheet schedule.
    
    Models overpayments, PMI termination, Prop 13 tax cap, operational friction,
    and leveraged home equity growth.
    """
    total_months = inputs.term_years * 12
    v0 = inputs.purchase_price
    p = calculate_loan_principal(v0, inputs.down_payment_pct)
    r = monthly_rate(inputs.annual_rate)
    contractual_m = calculate_monthly_payment(p, inputs.annual_rate, total_months)
    
    pmi_threshold = inputs.pmi_dropoff_ltv * v0
    monthly_pmi_premium = (inputs.pmi_rate * p / 12.0) if inputs.down_payment_pct < 0.20 else 0.0

    current_balance = p
    cum_interest = 0.0
    cum_principal = 0.0
    cum_outlay = 0.0
    cum_unrecoverable = 0.0

    schedule: List[MonthlyOwnershipState] = []

    for k in range(1, total_months + 1):
        year_idx = (k - 1) // 12
        year_num = year_idx + 1

        # 1. Overpayment allocation
        annual_overpay = inputs.annual_overpayments.get(year_num, 0.0)
        x_k = annual_overpay / 12.0

        # 2. Mortgage mechanics (if loan not yet extinguished)
        if current_balance > 0.0:
            interest_k = calculate_interest_payment(current_balance, r)
            sched_principal = calculate_principal_payment(contractual_m, interest_k)
            total_principal_k = sched_principal + x_k
            actual_contractual_m = contractual_m

            # Guard against overpaying past balance
            if total_principal_k >= current_balance:
                total_principal_k = current_balance
                sched_principal = min(sched_principal, current_balance)
                x_k = current_balance - sched_principal
                actual_contractual_m = interest_k + sched_principal
                current_balance = 0.0
            else:
                current_balance -= total_principal_k
        else:
            interest_k = 0.0
            sched_principal = 0.0
            x_k = 0.0
            total_principal_k = 0.0
            actual_contractual_m = 0.0

        # 3. PMI check (based on prior balance relative to original purchase price)
        pmi_k = monthly_pmi_premium if (current_balance > pmi_threshold and inputs.down_payment_pct < 0.20) else 0.0

        # 4. Property Tax under Proposition 13 (assessed value capped at 2% annual growth)
        assessed_v = v0 * (1.02 ** year_idx)
        prop_tax_k = (assessed_v * inputs.property_tax_rate) / 12.0

        # 5. Market Value & Equity
        home_value_k = v0 * ((1.0 + inputs.home_appreciation_rate) ** (k / 12.0))
        equity_k = home_value_k - current_balance

        # 6. Operational Friction (Insurance, HOA, Maintenance)
        insurance_k = (inputs.annual_insurance * ((1.0 + inputs.insurance_inflation_rate) ** year_idx)) / 12.0
        hoa_k = inputs.monthly_hoa * ((1.0 + inputs.hoa_inflation_rate) ** year_idx)
        maintenance_k = (home_value_k * inputs.maintenance_pct) / 12.0

        # 7. Cash Flow Aggregates
        outlay_k = actual_contractual_m + x_k + pmi_k + prop_tax_k + insurance_k + hoa_k + maintenance_k
        unrecoverable_k = interest_k + pmi_k + prop_tax_k + insurance_k + hoa_k + maintenance_k

        cum_interest += interest_k
        cum_principal += total_principal_k
        cum_outlay += outlay_k
        cum_unrecoverable += unrecoverable_k

        schedule.append(
            MonthlyOwnershipState(
                month=k,
                year=year_num,
                contractual_payment=actual_contractual_m,
                extra_principal=x_k,
                interest_payment=interest_k,
                scheduled_principal=sched_principal,
                total_principal_paid=total_principal_k,
                remaining_balance=current_balance,
                pmi=pmi_k,
                property_tax=prop_tax_k,
                insurance=insurance_k,
                hoa=hoa_k,
                maintenance=maintenance_k,
                total_cash_outlay=outlay_k,
                unrecoverable_cost=unrecoverable_k,
                home_market_value=home_value_k,
                assessed_value=assessed_v,
                home_equity=equity_k,
                cumulative_interest=cum_interest,
                cumulative_principal=cum_principal,
                cumulative_outlay=cum_outlay,
                cumulative_unrecoverable=cum_unrecoverable,
            )
        )

    return schedule


def aggregate_annual_schedule(
    schedule: List[MonthlyOwnershipState],
) -> List[AnnualOwnershipSummary]:
    """Aggregates a monthly ownership schedule into annual cash flows and year-end balances."""
    annual: List[AnnualOwnershipSummary] = []
    for idx in range(0, len(schedule), 12):
        year_slice = schedule[idx : idx + 12]
        if not year_slice:
            continue
        last_month = year_slice[-1]
        annual.append(
            AnnualOwnershipSummary(
                year=last_month.year,
                total_cash_outlay=sum(m.total_cash_outlay for m in year_slice),
                scheduled_principal=sum(m.scheduled_principal for m in year_slice),
                extra_principal=sum(m.extra_principal for m in year_slice),
                total_principal_paid=sum(m.total_principal_paid for m in year_slice),
                interest_payment=sum(m.interest_payment for m in year_slice),
                pmi=sum(m.pmi for m in year_slice),
                property_tax=sum(m.property_tax for m in year_slice),
                insurance=sum(m.insurance for m in year_slice),
                hoa=sum(m.hoa for m in year_slice),
                maintenance=sum(m.maintenance for m in year_slice),
                unrecoverable_cost=sum(m.unrecoverable_cost for m in year_slice),
                ending_balance=last_month.remaining_balance,
                ending_home_value=last_month.home_market_value,
                ending_assessed_value=last_month.assessed_value,
                ending_home_equity=last_month.home_equity,
            )
        )
    return annual


if __name__ == "__main__":
    # Self-test demonstrating expanded ownership model with overpayment in early years
    sample_inputs = OwnershipInputs(
        purchase_price=1_500_000.0,
        down_payment_pct=0.20,
        closing_costs_pct=0.02,
        annual_rate=0.0675,
        term_years=30,
        home_appreciation_rate=0.045,
        property_tax_rate=0.012,
        annual_insurance=1_800.0,
        monthly_hoa=450.0,
        maintenance_pct=0.0075,
        annual_overpayments={1: 24_000.0, 2: 24_000.0, 3: 24_000.0},  # $2k/mo extra in first 3 years
    )

    sched = generate_ownership_schedule(sample_inputs)
    payoff_month = next((m.month for m in sched if m.remaining_balance == 0.0), len(sched))

    print(f"Purchase Price: ${sample_inputs.purchase_price:,.2f}")
    print(f"Initial Cash Outlay: ${calculate_initial_cash_outlay(sample_inputs.purchase_price, sample_inputs.down_payment_pct, sample_inputs.closing_costs_pct):,.2f}")
    print(f"Contractual P&I Payment (M): ${calculate_monthly_payment(1_200_000, 0.0675, 360):,.2f}")
    print(f"Month 1 Outlay: ${sched[0].total_cash_outlay:,.2f} (Principal: ${sched[0].total_principal_paid:,.2f}, Unrecoverable: ${sched[0].unrecoverable_cost:,.2f})")
    print(f"Effective Payoff Horizon: Month {payoff_month} (Year {payoff_month/12:.1f})")
    print(f"Total Cumulative Interest: ${sched[-1].cumulative_interest:,.2f}")
    print(f"Year 30 Home Market Value: ${sched[-1].home_market_value:,.2f}")
    print(f"Year 30 Gross Home Equity: ${sched[-1].home_equity:,.2f}")
