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


@dataclass
class RentInputs:
    """Input parameters for the competing rent and investment opportunity cost path."""
    monthly_rent: float = 4_500.0                # Rent_0: Base Year-1 monthly rent
    rent_escalation_rate: float = 0.035          # g_rent: Annual lease renewal escalation rate
    investment_return_rate: float = 0.075        # R_m: Effective annual portfolio return (CAGR)


@dataclass(frozen=True)
class MonthlyComparisonState:
    """Monthly state comparing Buying vs. Renting + Investing the Difference."""
    month: int                   # k: Discrete month index (1 to n)
    year: int                    # y: Calendar year index (1 to term_years)
    ownership: MonthlyOwnershipState # Underlying buy-side state for month k
    rent: float                  # Rent_k: Monthly rent paid on the renting path
    monthly_delta: float         # Buy outlay - Rent (>0: renter saves/invests; <0: buyer invests)
    renter_contribution: float   # Positive cash added to W_rent in month k
    buyer_contribution: float    # Positive cash added to W_buy in month k
    renter_portfolio: float      # W_rent_k: Liquid investment portfolio on rent path
    buyer_side_portfolio: float  # W_buy_k: Side investment portfolio on buy path
    buyer_net_worth: float       # NW_buy_k: Home equity + W_buy_k (pre-exit/pre-tax)
    renter_net_worth: float      # NW_rent_k: W_rent_k (pre-exit/pre-tax)
    buy_advantage: float         # NW_buy_k - NW_rent_k
    cumulative_rent: float       # Sum of Rent_j for j in 1..k


@dataclass(frozen=True)
class AnnualComparisonSummary:
    """Annual summary of Rent vs. Buy cash flows and year-end pre-tax net worth."""
    year: int
    ownership: AnnualOwnershipSummary
    annual_rent: float
    net_cash_gap: float          # Annual buy outlay - annual rent
    ending_buyer_side_portfolio: float
    ending_buyer_net_worth: float
    ending_renter_net_worth: float
    ending_buy_advantage: float


# --- Pure Mathematical Functions ---

def monthly_rate(annual_rate: float) -> float:
    """Calculates effective monthly interest rate from nominal annual note rate.
    
    Formula: r = r_a / 12
    """
    return annual_rate / 12.0


def effective_monthly_return(annual_return_rate: float) -> float:
    """Converts an effective annual compound return (CAGR) to a monthly return rate.

    Formula: r_m = (1 + R_m)^(1/12) - 1
    """
    if annual_return_rate <= -1.0:
        return -1.0
    return (1.0 + annual_return_rate) ** (1.0 / 12.0) - 1.0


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


def calculate_prop13_tax(
    initial_assessed_value: float,
    tax_rate: float,
    year_index: int,
    home_appreciation_rate: float = 0.02,
) -> float:
    """Calculates California annual property tax under Proposition 13 / Prop 8.
    
    Assessed value growth is capped at min(g_v, 2%) per year:
        A_y = V_0 * (1 + min(g_v, 0.02))^y
        T_y = tau * A_y
    """
    assessed_value = initial_assessed_value * ((1.0 + min(home_appreciation_rate, 0.02)) ** year_index)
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
    monthly_pmi_premium = (inputs.pmi_rate * p / 12.0) if (p > pmi_threshold + 1e-6) else 0.0
    prop13_growth_rate = min(inputs.home_appreciation_rate, 0.02)

    current_balance = p
    cum_interest = 0.0
    cum_principal = 0.0
    cum_outlay = 0.0
    cum_unrecoverable = 0.0

    schedule: List[MonthlyOwnershipState] = []

    for k in range(1, total_months + 1):
        year_idx = (k - 1) // 12
        year_num = year_idx + 1
        prior_balance = current_balance

        # 1. Overpayment allocation
        annual_overpay = inputs.annual_overpayments.get(year_num, 0.0)
        x_k = annual_overpay / 12.0

        # 2. Mortgage mechanics (if loan not yet extinguished)
        if prior_balance > 0.0:
            interest_k = calculate_interest_payment(prior_balance, r)
            sched_principal = calculate_principal_payment(contractual_m, interest_k)
            total_principal_k = sched_principal + x_k
            actual_contractual_m = contractual_m

            # Guard against overpaying past balance
            if total_principal_k >= prior_balance:
                total_principal_k = prior_balance
                sched_principal = min(sched_principal, prior_balance)
                x_k = prior_balance - sched_principal
                actual_contractual_m = interest_k + sched_principal
                current_balance = 0.0
            else:
                current_balance = prior_balance - total_principal_k
        else:
            interest_k = 0.0
            sched_principal = 0.0
            x_k = 0.0
            total_principal_k = 0.0
            actual_contractual_m = 0.0

        # 3. PMI check (strictly based on prior month balance B_{k-1} > 0.80 * V_0 per HPA)
        pmi_k = monthly_pmi_premium if (prior_balance > pmi_threshold + 1e-6) else 0.0

        # 4. Property Tax under Prop 13 / Prop 8 (assessed value capped at min(g_v, 2%) annual growth)
        assessed_v = v0 * ((1.0 + prop13_growth_rate) ** year_idx)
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


def _summarize_ownership_slice(year_slice: List[MonthlyOwnershipState]) -> AnnualOwnershipSummary:
    """Reduces a 12-month ownership slice into an AnnualOwnershipSummary."""
    last_month = year_slice[-1]
    return AnnualOwnershipSummary(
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


def aggregate_annual_schedule(
    schedule: List[MonthlyOwnershipState],
) -> List[AnnualOwnershipSummary]:
    """Aggregates a monthly ownership schedule into annual cash flows and year-end balances."""
    annual: List[AnnualOwnershipSummary] = []
    for idx in range(0, len(schedule), 12):
        year_slice = schedule[idx : idx + 12]
        if year_slice:
            annual.append(_summarize_ownership_slice(year_slice))
    return annual


def generate_comparison_schedule(
    buy_inputs: OwnershipInputs, rent_inputs: RentInputs
) -> List[MonthlyComparisonState]:
    """Generates month-by-month Buy vs. Rent comparison using bidirectional two-side-fund parity."""
    ownership_schedule = generate_ownership_schedule(buy_inputs)
    r_m = effective_monthly_return(rent_inputs.investment_return_rate)

    # Day-0 capital: renter invests initial cash outlay (D + C_close); buyer starts side fund at 0
    w_rent = calculate_initial_cash_outlay(
        buy_inputs.purchase_price, buy_inputs.down_payment_pct, buy_inputs.closing_costs_pct
    )
    w_buy = 0.0
    cum_rent = 0.0

    comparison: List[MonthlyComparisonState] = []
    for own_state in ownership_schedule:
        year_idx = (own_state.month - 1) // 12
        rent_k = rent_inputs.monthly_rent * ((1.0 + rent_inputs.rent_escalation_rate) ** year_idx)
        cum_rent += rent_k

        delta_k = own_state.total_cash_outlay - rent_k
        renter_contrib = max(0.0, delta_k)
        buyer_contrib = max(0.0, -delta_k)

        w_rent = w_rent * (1.0 + r_m) + renter_contrib
        w_buy = w_buy * (1.0 + r_m) + buyer_contrib

        nw_buy = own_state.home_equity + w_buy
        nw_rent = w_rent

        comparison.append(
            MonthlyComparisonState(
                month=own_state.month,
                year=own_state.year,
                ownership=own_state,
                rent=rent_k,
                monthly_delta=delta_k,
                renter_contribution=renter_contrib,
                buyer_contribution=buyer_contrib,
                renter_portfolio=w_rent,
                buyer_side_portfolio=w_buy,
                buyer_net_worth=nw_buy,
                renter_net_worth=nw_rent,
                buy_advantage=nw_buy - nw_rent,
                cumulative_rent=cum_rent,
            )
        )

    return comparison


def aggregate_comparison_annual_schedule(
    schedule: List[MonthlyComparisonState],
) -> List[AnnualComparisonSummary]:
    """Aggregates a monthly comparison schedule into annual cash flows and year-end wealth."""
    annual: List[AnnualComparisonSummary] = []
    for idx in range(0, len(schedule), 12):
        year_slice = schedule[idx : idx + 12]
        if not year_slice:
            continue
        own_summary = _summarize_ownership_slice([m.ownership for m in year_slice])
        last_month = year_slice[-1]
        annual_rent = sum(m.rent for m in year_slice)
        annual.append(
            AnnualComparisonSummary(
                year=last_month.year,
                ownership=own_summary,
                annual_rent=annual_rent,
                net_cash_gap=own_summary.total_cash_outlay - annual_rent,
                ending_buyer_side_portfolio=last_month.buyer_side_portfolio,
                ending_buyer_net_worth=last_month.buyer_net_worth,
                ending_renter_net_worth=last_month.renter_net_worth,
                ending_buy_advantage=last_month.buy_advantage,
            )
        )
    return annual


def find_breakeven_month(schedule: List[MonthlyComparisonState]) -> Optional[int]:
    """Returns the sustained breakeven month from which Buyer Net Worth leads through horizon end."""
    if not schedule or schedule[-1].buy_advantage < 0.0:
        return None
    for idx in range(len(schedule) - 1, -1, -1):
        if schedule[idx].buy_advantage < 0.0:
            return schedule[idx + 1].month
    return schedule[0].month


if __name__ == "__main__":
    # Self-test demonstrating Rent vs. Buy comparison with early overpayment
    sample_buy = OwnershipInputs(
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
        annual_overpayments={1: 24_000.0, 2: 24_000.0, 3: 24_000.0},
    )
    sample_rent = RentInputs(
        monthly_rent=4_500.0,
        rent_escalation_rate=0.035,
        investment_return_rate=0.075,
    )

    comp = generate_comparison_schedule(sample_buy, sample_rent)
    payoff_month = next((m.month for m in comp if m.ownership.remaining_balance == 0.0), len(comp))
    breakeven_month = find_breakeven_month(comp)

    print(f"Purchase Price: ${sample_buy.purchase_price:,.2f}")
    print(f"Initial Cash Outlay (W_rent_0): ${calculate_initial_cash_outlay(sample_buy.purchase_price, sample_buy.down_payment_pct, sample_buy.closing_costs_pct):,.2f}")
    print(f"Month 1 Buy Outlay: ${comp[0].ownership.total_cash_outlay:,.2f} vs Rent: ${comp[0].rent:,.2f} (Delta: ${comp[0].monthly_delta:,.2f})")
    print(f"Effective Payoff Horizon: Month {payoff_month} (Year {payoff_month/12:.1f})")
    print(f"Net Worth Breakeven: {'Never' if breakeven_month is None else f'Month {breakeven_month} (Year {breakeven_month/12:.1f})'}")
    print(f"Year 30 Buyer Net Worth (pre-tax/exit): ${comp[-1].buyer_net_worth:,.2f} (Home Equity: ${comp[-1].ownership.home_equity:,.2f} + Side Fund: ${comp[-1].buyer_side_portfolio:,.2f})")
    print(f"Year 30 Renter Net Worth (pre-tax): ${comp[-1].renter_net_worth:,.2f}")
    print(f"Year 30 Buy Advantage: ${comp[-1].buy_advantage:,.2f}")
