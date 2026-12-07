"""Core mathematical modeling formulas for rent vs. buy financial decision analysis.

All formulas strictly correspond to the mathematical derivations in docs/explanations/.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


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
    """All input parameters for the expanded homeownership financial model.

    Defaults are calibrated for a 3-bedroom townhome in Sunnyvale / Mountain View /
    Cupertino (Santa Clara County, CA) as of late 2026.
    """
    purchase_price: float = 1_600_000.0          # V_0: Initial property purchase price (3BR Silicon Valley townhome)
    down_payment_pct: float = 0.20               # d: Down payment fraction (e.g. 0.20 = 20%)
    closing_costs_pct: float = 0.01              # c_close: Sunk upfront buyer closing friction (excl. prepaids)
    annual_rate: float = 0.0725                  # r_a: Nominal annual 30-yr fixed mortgage note rate
    term_years: int = 30                         # Total contractual loan term in years
    horizon_years: int = 50                      # Total analysis horizon in years (can exceed term_years)
    home_appreciation_rate: float = 0.045        # g_v: Annual compound home price appreciation rate (attached/townhome)
    property_tax_rate: float = 0.012             # tau: Santa Clara County ad valorem tax + local bonds/assessments
    annual_insurance: float = 1_200.0            # Ins_0: Base Year-1 HO-6 walls-in townhome insurance premium
    insurance_inflation_rate: float = 0.045      # g_ins: Annual inflation on CA insurance premiums
    monthly_hoa: float = 550.0                   # HOA_0: Base Year-1 monthly townhome HOA dues
    hoa_inflation_rate: float = 0.045            # g_hoa: Annual escalation rate on Bay Area HOA dues
    maintenance_pct: float = 0.005               # m: Interior CapEx & special-assessment reserve (% of home value)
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
    monthly_rent: float = 6_000.0                # Rent_0: Base Year-1 monthly rent (3BR Sunnyvale/MV/Cupertino TH)
    rent_escalation_rate: float = 0.06           # g_rent: Silicon Valley annual rent escalation rate
    investment_return_rate: float = 0.075        # R_m: Effective annual portfolio return (CAGR)


@dataclass
class TaxInputs:
    """Taxpayer profile and 2026 statutory Federal & California tax assumptions."""
    enabled: bool = True                         # Toggle ongoing tax deductions & dividend drag
    filing_status: str = "mfj"                   # "mfj" (Married Filing Jointly) or "single"
    annual_income: float = 500_000.0             # Y_0: Base Year-1 household gross income
    tax_inflation_rate: float = 0.025            # pi: Annual CPI escalation for brackets & Std Deduction
    dividend_yield: float = 0.015                # q: Annual qualified dividend yield carved out of R_m
    extend_obbba_salt: bool = False              # If False, $40.4k SALT cap reverts to $10k in 2030 (Yr 5+)


@dataclass
class ExitInputs:
    """Exit transaction friction and liquidation tax assumptions at holding horizon k."""
    enabled: bool = True                         # Toggle selling costs & exit capital gains taxes
    selling_cost_pct: float = 0.06               # c_sell: Realtor fees, transfer taxes, staging (% of V_k)
    tax_brokerage_liquidation: bool = True       # Tax unrealized brokerage gains on liquidation at exit


@dataclass(frozen=True)
class AnnualTaxSummary:
    """Annual Federal + California tax breakdown comparing Buyer vs. Renter."""
    year: int
    cpi_scale: float
    gross_income: float
    salt_cap: float
    ca_tax_rent: float
    ca_tax_buy: float
    fed_tax_rent: float
    fed_tax_buy: float
    ca_taxable_rent: float
    ca_taxable_buy: float
    fed_taxable_rent: float
    fed_taxable_buy: float
    total_tax_shield: float      # Total annual income tax saved by Buyer vs. Renter
    dividend_tax_rate: float     # Combined Fed LTCG + NIIT + CA marginal rate on dividends
    buyer_itemized_fed: float
    renter_itemized_fed: float
    buyer_itemized_ca: float


@dataclass(frozen=True)
class MonthlyComparisonState:
    """Monthly state comparing Buying vs. Renting + Investing the Difference."""
    month: int                   # k: Discrete month index (1 to n)
    year: int                    # y: Calendar year index (1 to horizon_years)
    ownership: MonthlyOwnershipState # Underlying buy-side state for month k
    annual_tax: AnnualTaxSummary # Governing annual tax breakdown for calendar year y
    rent: float                  # Rent_k: Monthly rent paid on the renting path
    tax_shield: float            # Monthly income tax savings credited to Buyer (TaxShield_y / 12)
    after_tax_buy_outlay: float  # Buyer cash outlay net of monthly income tax shield
    monthly_delta: float         # After-tax buy outlay - Rent (>0: renter invests; <0: buyer invests)
    renter_contribution: float   # Positive cash added to W_rent in month k
    buyer_contribution: float    # Positive cash added to W_buy in month k
    renter_dividend_tax: float   # Dividend tax withheld from W_rent in month k
    buyer_dividend_tax: float    # Dividend tax withheld from W_buy in month k
    renter_portfolio: float      # W_rent_k: Liquid investment portfolio on rent path
    buyer_side_portfolio: float  # W_buy_k: Side investment portfolio on buy path
    renter_cost_basis: float     # Cost basis in W_rent_k (tracks contributions + taxed dividends)
    buyer_side_cost_basis: float # Cost basis in W_buy_k
    buyer_net_worth: float       # NW_buy_k: Home equity + W_buy_k (pre-exit)
    renter_net_worth: float      # NW_rent_k: W_rent_k (pre-exit)
    buy_advantage: float         # NW_buy_k - NW_rent_k (pre-exit)
    selling_cost: float          # SellCost_k: Transaction cost if home sold in month k
    home_taxable_gain: float     # Home capital gain above Section 121 exclusion ($250k/$500k if k >= 24)
    home_exit_tax: float         # Fed + CA capital gains tax on home sale in month k
    buyer_side_exit_tax: float   # Liquidation tax on Buyer side portfolio if liquidated in month k
    renter_exit_tax: float       # Liquidation tax on Renter portfolio if liquidated in month k
    buyer_exit_net_worth: float  # True after-tax liquidation cash for Buyer at month k
    renter_exit_net_worth: float # True after-tax liquidation cash for Renter at month k
    buy_exit_advantage: float    # buyer_exit_net_worth - renter_exit_net_worth
    cumulative_rent: float       # Sum of Rent_j for j in 1..k


@dataclass(frozen=True)
class AnnualComparisonSummary:
    """Annual summary of Rent vs. Buy cash flows and year-end net worth."""
    year: int
    ownership: AnnualOwnershipSummary
    tax: AnnualTaxSummary
    annual_rent: float
    after_tax_buy_outlay: float
    net_cash_gap: float          # Annual after-tax buy outlay - annual rent
    annual_dividend_tax_renter: float
    annual_dividend_tax_buyer: float
    ending_buyer_side_portfolio: float
    ending_renter_cost_basis: float
    ending_buyer_side_cost_basis: float
    ending_buyer_net_worth: float
    ending_renter_net_worth: float
    ending_buy_advantage: float
    ending_selling_cost: float
    ending_home_exit_tax: float
    ending_buyer_side_exit_tax: float
    ending_renter_exit_tax: float
    ending_buyer_exit_net_worth: float
    ending_renter_exit_net_worth: float
    ending_buy_exit_advantage: float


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


# --- 2026 Statutory Tax Tables & Calculation Helpers ---

_FED_STD_DED_2026 = {"single": 16_100.0, "mfj": 32_200.0}
_CA_STD_DED_2026 = {"single": 5_900.0, "mfj": 11_800.0}
_NIIT_THRESHOLD = {"single": 200_000.0, "mfj": 250_000.0}  # Unindexed nominal threshold

_FED_ORD_BRACKETS_2026: Dict[str, List[Tuple[float, float]]] = {
    "single": [
        (12_400.0, 0.10), (50_400.0, 0.12), (105_700.0, 0.22), (201_775.0, 0.24),
        (256_225.0, 0.32), (640_600.0, 0.35), (float("inf"), 0.37),
    ],
    "mfj": [
        (24_800.0, 0.10), (100_800.0, 0.12), (211_400.0, 0.22), (403_550.0, 0.24),
        (512_450.0, 0.32), (768_700.0, 0.35), (float("inf"), 0.37),
    ],
}

_FED_LTCG_BRACKETS_2026: Dict[str, List[Tuple[float, float]]] = {
    "single": [(49_450.0, 0.00), (545_500.0, 0.15), (float("inf"), 0.20)],
    "mfj": [(98_900.0, 0.00), (613_700.0, 0.15), (float("inf"), 0.20)],
}

# CA 2026 base Schedule X/Y (1% to 12.3%); 1% Mental Health Services Tax over $1M is unindexed
_CA_BASE_BRACKETS_2026: Dict[str, List[Tuple[float, float]]] = {
    "single": [
        (11_456.0, 0.01), (27_157.0, 0.02), (42_861.0, 0.04), (59_498.0, 0.06),
        (75_197.0, 0.08), (384_109.0, 0.093), (460_927.0, 0.103), (768_213.0, 0.113),
        (float("inf"), 0.123),
    ],
    "mfj": [
        (22_912.0, 0.01), (54_314.0, 0.02), (85_722.0, 0.04), (118_996.0, 0.06),
        (150_394.0, 0.08), (768_218.0, 0.093), (921_854.0, 0.103), (1_536_426.0, 0.113),
        (float("inf"), 0.123),
    ],
}


def _progressive_tax(
    taxable_income: float, brackets: List[Tuple[float, float]], index_scale: float = 1.0
) -> float:
    """Computes progressive income tax over scaled bracket upper bounds."""
    if taxable_income <= 0.0:
        return 0.0
    tax = 0.0
    prev_limit = 0.0
    for limit, rate in brackets:
        scaled_limit = limit * index_scale if limit != float("inf") else float("inf")
        if taxable_income <= prev_limit:
            break
        taxable_in_band = min(taxable_income, scaled_limit) - prev_limit
        tax += taxable_in_band * rate
        prev_limit = scaled_limit
    return tax


def _marginal_rate(
    taxable_income: float, brackets: List[Tuple[float, float]], index_scale: float = 1.0
) -> float:
    """Returns the marginal tax rate applicable at the given taxable income."""
    inc = max(0.0, taxable_income)
    for limit, rate in brackets:
        scaled_limit = limit * index_scale if limit != float("inf") else float("inf")
        if inc <= scaled_limit:
            return rate
    return brackets[-1][1]


def compute_california_income_tax(
    taxable_income: float, filing_status: str, index_scale: float = 1.0
) -> float:
    """Computes 2026 California Form 540 income tax including unindexed 1% surcharge > $1M."""
    base_tax = _progressive_tax(taxable_income, _CA_BASE_BRACKETS_2026[filing_status], index_scale)
    surcharge = 0.01 * max(0.0, taxable_income - 1_000_000.0)
    return base_tax + surcharge


def california_marginal_rate(
    taxable_income: float, filing_status: str, index_scale: float = 1.0
) -> float:
    """Returns combined California marginal rate (base bracket + 1% surcharge if > $1M)."""
    base_rate = _marginal_rate(taxable_income, _CA_BASE_BRACKETS_2026[filing_status], index_scale)
    surcharge_rate = 0.01 if taxable_income > 1_000_000.0 else 0.0
    return base_rate + surcharge_rate


def compute_salt_cap(year_idx: int, magi: float, extend_obbba_salt: bool = False) -> float:
    """Computes Federal SALT deduction cap under 2026 OBBBA law (reverts to $10k in 2030 unless extended)."""
    if year_idx >= 4 and not extend_obbba_salt:
        return 10_000.0
    obbba_scale = 1.01 ** year_idx
    base_cap = 40_400.0 * obbba_scale
    phaseout_start = 505_000.0 * obbba_scale
    phased_cap = base_cap - 0.30 * max(0.0, magi - phaseout_start)
    return max(10_000.0, phased_cap)


def compute_annual_tax_summary(
    year_num: int,
    annual_interest: float,
    avg_balance: float,
    annual_pmi: float,
    annual_property_tax: float,
    tax_inputs: TaxInputs,
) -> AnnualTaxSummary:
    """Computes exact annual Federal + California tax liability difference between Buyer and Renter."""
    status = "single" if tax_inputs.filing_status.lower() == "single" else "mfj"
    year_idx = year_num - 1
    cpi_scale = (1.0 + tax_inputs.tax_inflation_rate) ** year_idx
    gross_income = tax_inputs.annual_income * cpi_scale

    if not tax_inputs.enabled:
        return AnnualTaxSummary(
            year=year_num, cpi_scale=cpi_scale, gross_income=gross_income, salt_cap=0.0,
            ca_tax_rent=0.0, ca_tax_buy=0.0, fed_tax_rent=0.0, fed_tax_buy=0.0,
            ca_taxable_rent=0.0, ca_taxable_buy=0.0, fed_taxable_rent=0.0, fed_taxable_buy=0.0,
            total_tax_shield=0.0, dividend_tax_rate=0.0,
            buyer_itemized_fed=0.0, renter_itemized_fed=0.0, buyer_itemized_ca=0.0,
        )

    # 1. California Form 540 (solved first because exact CA tax enters Federal SALT)
    ca_std = _CA_STD_DED_2026[status] * cpi_scale
    ca_mid_ratio = min(1.0, 1_000_000.0 / avg_balance) if avg_balance > 0.0 else 0.0
    ca_mid = annual_interest * ca_mid_ratio
    ca_buy_itemized = ca_mid + annual_property_tax

    ca_ded_rent = ca_std
    ca_ded_buy = max(ca_std, ca_buy_itemized)
    ca_taxable_rent = max(0.0, gross_income - ca_ded_rent)
    ca_taxable_buy = max(0.0, gross_income - ca_ded_buy)
    ca_tax_rent = compute_california_income_tax(ca_taxable_rent, status, cpi_scale)
    ca_tax_buy = compute_california_income_tax(ca_taxable_buy, status, cpi_scale)

    # 2. Federal Form 1040 (uses actual CA taxes paid by each path)
    fed_std = _FED_STD_DED_2026[status] * cpi_scale
    fed_mid_ratio = min(1.0, 750_000.0 / avg_balance) if avg_balance > 0.0 else 0.0
    fed_mid = annual_interest * fed_mid_ratio

    # 2026 OBBBA PMI deductibility: phases out 10% per $1k above $100k AGI (0 at >= $110k)
    if annual_pmi > 0.0 and gross_income < 110_000.0:
        excess_thousands = max(0.0, gross_income - 100_000.0) / 1_000.0
        pmi_phaseout_factor = max(0.0, 1.0 - 0.10 * excess_thousands)
        deductible_pmi = annual_pmi * fed_mid_ratio * pmi_phaseout_factor
    else:
        deductible_pmi = 0.0

    salt_cap = compute_salt_cap(year_idx, gross_income, tax_inputs.extend_obbba_salt)
    salt_rent = min(ca_tax_rent, salt_cap)
    salt_buy = min(ca_tax_buy + annual_property_tax, salt_cap)

    fed_buy_itemized = fed_mid + deductible_pmi + salt_buy
    fed_ded_rent = max(fed_std, salt_rent)
    fed_ded_buy = max(fed_std, fed_buy_itemized)

    fed_taxable_rent = max(0.0, gross_income - fed_ded_rent)
    fed_taxable_buy = max(0.0, gross_income - fed_ded_buy)
    fed_tax_rent = _progressive_tax(fed_taxable_rent, _FED_ORD_BRACKETS_2026[status], cpi_scale)
    fed_tax_buy = _progressive_tax(fed_taxable_buy, _FED_ORD_BRACKETS_2026[status], cpi_scale)

    total_shield = (fed_tax_rent - fed_tax_buy) + (ca_tax_rent - ca_tax_buy)

    # 3. Marginal dividend tax rate (Fed LTCG + 3.8% NIIT + CA ordinary marginal rate)
    fed_ltcg_rate = _marginal_rate(fed_taxable_rent, _FED_LTCG_BRACKETS_2026[status], cpi_scale)
    niit_rate = 0.038 if gross_income > _NIIT_THRESHOLD[status] else 0.0
    ca_marg = california_marginal_rate(ca_taxable_rent, status, cpi_scale)
    div_tax_rate = fed_ltcg_rate + niit_rate + ca_marg

    return AnnualTaxSummary(
        year=year_num,
        cpi_scale=cpi_scale,
        gross_income=gross_income,
        salt_cap=salt_cap,
        ca_tax_rent=ca_tax_rent,
        ca_tax_buy=ca_tax_buy,
        fed_tax_rent=fed_tax_rent,
        fed_tax_buy=fed_tax_buy,
        ca_taxable_rent=ca_taxable_rent,
        ca_taxable_buy=ca_taxable_buy,
        fed_taxable_rent=fed_taxable_rent,
        fed_taxable_buy=fed_taxable_buy,
        total_tax_shield=total_shield,
        dividend_tax_rate=div_tax_rate,
        buyer_itemized_fed=fed_buy_itemized,
        renter_itemized_fed=salt_rent,
        buyer_itemized_ca=ca_buy_itemized,
    )


_SECTION_121_EXCLUSION = {"single": 250_000.0, "mfj": 500_000.0}


def compute_exit_capital_gains_tax(
    taxable_gain: float,
    gross_income: float,
    ord_fed_taxable: float,
    ord_ca_taxable: float,
    filing_status: str,
    cpi_scale: float,
    is_long_term: bool,
) -> float:
    """Stacks exit capital gains onto regular Year-y taxable income for Fed LTCG/Ord + NIIT + CA tax."""
    if taxable_gain <= 0.0:
        return 0.0
    status = "single" if filing_status.lower() == "single" else "mfj"
    fed_brackets = _FED_LTCG_BRACKETS_2026[status] if is_long_term else _FED_ORD_BRACKETS_2026[status]
    fed_tax = (
        _progressive_tax(ord_fed_taxable + taxable_gain, fed_brackets, cpi_scale)
        - _progressive_tax(ord_fed_taxable, fed_brackets, cpi_scale)
    )
    niit_eligible = min(taxable_gain, max(0.0, (gross_income + taxable_gain) - _NIIT_THRESHOLD[status]))
    niit_tax = 0.038 * niit_eligible
    ca_tax = (
        compute_california_income_tax(ord_ca_taxable + taxable_gain, status, cpi_scale)
        - compute_california_income_tax(ord_ca_taxable, status, cpi_scale)
    )
    return fed_tax + niit_tax + ca_tax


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
    loan_months = inputs.term_years * 12
    total_months = max(1, inputs.horizon_years * 12)
    v0 = inputs.purchase_price
    p = calculate_loan_principal(v0, inputs.down_payment_pct)
    r = monthly_rate(inputs.annual_rate)
    contractual_m = calculate_monthly_payment(p, inputs.annual_rate, loan_months)
    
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

            # Guard against overpaying past balance or final loan-term month rounding dust
            if k == loan_months or total_principal_k >= prior_balance:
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
    buy_inputs: OwnershipInputs,
    rent_inputs: RentInputs,
    tax_inputs: Optional[TaxInputs] = None,
    exit_inputs: Optional[ExitInputs] = None,
) -> List[MonthlyComparisonState]:
    """Generates month-by-month Buy vs. Rent comparison with ongoing taxes and terminal exit valuation."""
    ownership_schedule = generate_ownership_schedule(buy_inputs)
    eff_tax = tax_inputs if tax_inputs is not None else TaxInputs(enabled=False)
    eff_exit = exit_inputs if exit_inputs is not None else ExitInputs(enabled=False)
    status = "single" if eff_tax.filing_status.lower() == "single" else "mfj"
    r_m = effective_monthly_return(rent_inputs.investment_return_rate)
    q_m = (eff_tax.dividend_yield / 12.0) if eff_tax.enabled else 0.0

    # Pre-compute annual Federal + California tax summary per year
    annual_taxes: Dict[int, AnnualTaxSummary] = {}
    for idx in range(0, len(ownership_schedule), 12):
        year_slice = ownership_schedule[idx : idx + 12]
        if not year_slice:
            continue
        year_num = year_slice[0].year
        active = [m for m in year_slice if m.interest_payment > 0.0 or m.total_principal_paid > 0.0]
        avg_balance = (
            sum(m.remaining_balance + 0.5 * m.total_principal_paid for m in active) / len(active)
            if active
            else 0.0
        )
        annual_taxes[year_num] = compute_annual_tax_summary(
            year_num=year_num,
            annual_interest=sum(m.interest_payment for m in year_slice),
            avg_balance=avg_balance,
            annual_pmi=sum(m.pmi for m in year_slice),
            annual_property_tax=sum(m.property_tax for m in year_slice),
            tax_inputs=eff_tax,
        )

    # Day-0 capital: renter invests initial cash outlay (D + C_close); buyer starts side fund at 0
    w_rent = calculate_initial_cash_outlay(
        buy_inputs.purchase_price, buy_inputs.down_payment_pct, buy_inputs.closing_costs_pct
    )
    renter_basis = w_rent
    w_buy = 0.0
    buyer_basis = 0.0
    cum_rent = 0.0

    comparison: List[MonthlyComparisonState] = []
    for own_state in ownership_schedule:
        year_idx = (own_state.month - 1) // 12
        rent_k = rent_inputs.monthly_rent * ((1.0 + rent_inputs.rent_escalation_rate) ** year_idx)
        cum_rent += rent_k

        tax_yr = annual_taxes[own_state.year]
        tax_shield_k = tax_yr.total_tax_shield / 12.0
        after_tax_outlay_k = own_state.total_cash_outlay - tax_shield_k

        delta_k = after_tax_outlay_k - rent_k
        renter_contrib = max(0.0, delta_k)
        buyer_contrib = max(0.0, -delta_k)

        renter_div = w_rent * q_m
        renter_div_tax = renter_div * tax_yr.dividend_tax_rate
        w_rent = w_rent * (1.0 + r_m) - renter_div_tax + renter_contrib
        renter_basis += (renter_div - renter_div_tax) + renter_contrib

        buyer_div = w_buy * q_m
        buyer_div_tax = buyer_div * tax_yr.dividend_tax_rate
        w_buy = w_buy * (1.0 + r_m) - buyer_div_tax + buyer_contrib
        buyer_basis += (buyer_div - buyer_div_tax) + buyer_contrib

        nw_buy = own_state.home_equity + w_buy
        nw_rent = w_rent

        # Terminal exit liquidation if both paths sell/liquidate at month k
        selling_cost_k = eff_exit.selling_cost_pct * own_state.home_market_value if eff_exit.enabled else 0.0
        if eff_exit.enabled and eff_tax.enabled:
            realized_home_gain = max(
                0.0, (own_state.home_market_value - selling_cost_k) - buy_inputs.purchase_price
            )
            sec121_excl = _SECTION_121_EXCLUSION[status] if own_state.month >= 24 else 0.0
            home_taxable_gain_k = max(0.0, realized_home_gain - sec121_excl)
            is_lt = own_state.month > 12

            home_exit_tax_k = compute_exit_capital_gains_tax(
                home_taxable_gain_k,
                tax_yr.gross_income,
                tax_yr.fed_taxable_buy,
                tax_yr.ca_taxable_buy,
                status,
                tax_yr.cpi_scale,
                is_lt,
            )
            if eff_exit.tax_brokerage_liquidation:
                side_gain_k = max(0.0, w_buy - buyer_basis)
                total_buy_exit_tax = compute_exit_capital_gains_tax(
                    home_taxable_gain_k + side_gain_k,
                    tax_yr.gross_income,
                    tax_yr.fed_taxable_buy,
                    tax_yr.ca_taxable_buy,
                    status,
                    tax_yr.cpi_scale,
                    is_lt,
                )
                buyer_side_exit_tax_k = total_buy_exit_tax - home_exit_tax_k
                renter_gain_k = max(0.0, w_rent - renter_basis)
                renter_exit_tax_k = compute_exit_capital_gains_tax(
                    renter_gain_k,
                    tax_yr.gross_income,
                    tax_yr.fed_taxable_rent,
                    tax_yr.ca_taxable_rent,
                    status,
                    tax_yr.cpi_scale,
                    is_lt,
                )
            else:
                buyer_side_exit_tax_k = 0.0
                renter_exit_tax_k = 0.0
        else:
            home_taxable_gain_k = 0.0
            home_exit_tax_k = 0.0
            buyer_side_exit_tax_k = 0.0
            renter_exit_tax_k = 0.0

        nw_buy_exit = nw_buy - selling_cost_k - home_exit_tax_k - buyer_side_exit_tax_k
        nw_rent_exit = nw_rent - renter_exit_tax_k

        comparison.append(
            MonthlyComparisonState(
                month=own_state.month,
                year=own_state.year,
                ownership=own_state,
                annual_tax=tax_yr,
                rent=rent_k,
                tax_shield=tax_shield_k,
                after_tax_buy_outlay=after_tax_outlay_k,
                monthly_delta=delta_k,
                renter_contribution=renter_contrib,
                buyer_contribution=buyer_contrib,
                renter_dividend_tax=renter_div_tax,
                buyer_dividend_tax=buyer_div_tax,
                renter_portfolio=w_rent,
                buyer_side_portfolio=w_buy,
                renter_cost_basis=renter_basis,
                buyer_side_cost_basis=buyer_basis,
                buyer_net_worth=nw_buy,
                renter_net_worth=nw_rent,
                buy_advantage=nw_buy - nw_rent,
                selling_cost=selling_cost_k,
                home_taxable_gain=home_taxable_gain_k,
                home_exit_tax=home_exit_tax_k,
                buyer_side_exit_tax=buyer_side_exit_tax_k,
                renter_exit_tax=renter_exit_tax_k,
                buyer_exit_net_worth=nw_buy_exit,
                renter_exit_net_worth=nw_rent_exit,
                buy_exit_advantage=nw_buy_exit - nw_rent_exit,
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
        after_tax_outlay = sum(m.after_tax_buy_outlay for m in year_slice)
        annual.append(
            AnnualComparisonSummary(
                year=last_month.year,
                ownership=own_summary,
                tax=last_month.annual_tax,
                annual_rent=annual_rent,
                after_tax_buy_outlay=after_tax_outlay,
                net_cash_gap=after_tax_outlay - annual_rent,
                annual_dividend_tax_renter=sum(m.renter_dividend_tax for m in year_slice),
                annual_dividend_tax_buyer=sum(m.buyer_dividend_tax for m in year_slice),
                ending_buyer_side_portfolio=last_month.buyer_side_portfolio,
                ending_renter_cost_basis=last_month.renter_cost_basis,
                ending_buyer_side_cost_basis=last_month.buyer_side_cost_basis,
                ending_buyer_net_worth=last_month.buyer_net_worth,
                ending_renter_net_worth=last_month.renter_net_worth,
                ending_buy_advantage=last_month.buy_advantage,
                ending_selling_cost=last_month.selling_cost,
                ending_home_exit_tax=last_month.home_exit_tax,
                ending_buyer_side_exit_tax=last_month.buyer_side_exit_tax,
                ending_renter_exit_tax=last_month.renter_exit_tax,
                ending_buyer_exit_net_worth=last_month.buyer_exit_net_worth,
                ending_renter_exit_net_worth=last_month.renter_exit_net_worth,
                ending_buy_exit_advantage=last_month.buy_exit_advantage,
            )
        )
    return annual


def find_breakeven_month(
    schedule: List[MonthlyComparisonState], use_exit: bool = True
) -> Optional[int]:
    """Returns the sustained breakeven month from which Buyer Net Worth leads through horizon end."""
    if not schedule:
        return None
    val = lambda m: m.buy_exit_advantage if use_exit else m.buy_advantage
    if val(schedule[-1]) < 0.0:
        return None
    for idx in range(len(schedule) - 1, -1, -1):
        if val(schedule[idx]) < 0.0:
            return schedule[idx + 1].month
    return schedule[0].month


if __name__ == "__main__":
    # Self-test demonstrating Rent vs. Buy comparison with 2026 taxes & exit liquidation
    sample_buy = OwnershipInputs(
        purchase_price=1_600_000.0,
        down_payment_pct=0.20,
        closing_costs_pct=0.01,
        annual_rate=0.0725,
        term_years=30,
        horizon_years=50,
        home_appreciation_rate=0.045,
        property_tax_rate=0.012,
        annual_insurance=1_200.0,
        insurance_inflation_rate=0.045,
        monthly_hoa=550.0,
        hoa_inflation_rate=0.045,
        maintenance_pct=0.005,
        annual_overpayments={1: 24_000.0, 2: 24_000.0, 3: 24_000.0},
    )
    sample_rent = RentInputs(
        monthly_rent=6_000.0,
        rent_escalation_rate=0.06,
        investment_return_rate=0.075,
    )
    sample_tax = TaxInputs(
        enabled=True,
        filing_status="mfj",
        annual_income=500_000.0,
        tax_inflation_rate=0.025,
        dividend_yield=0.015,
    )
    sample_exit = ExitInputs(
        enabled=True,
        selling_cost_pct=0.06,
        tax_brokerage_liquidation=True,
    )

    comp = generate_comparison_schedule(sample_buy, sample_rent, sample_tax, sample_exit)
    payoff_month = next((m.month for m in comp if m.ownership.remaining_balance == 0.0), None)
    breakeven_month = find_breakeven_month(comp, use_exit=True)

    print(f"Purchase Price: ${sample_buy.purchase_price:,.2f}")
    print(f"Year 1 Income Tax Shield ($500k MFJ): ${comp[0].annual_tax.total_tax_shield:,.2f}")
    print(f"Effective Payoff Horizon: {'Active' if payoff_month is None else f'Month {payoff_month} (Year {payoff_month/12:.1f})'}")
    print(f"Exit Net Worth Breakeven: {'Never' if breakeven_month is None else f'Month {breakeven_month} (Year {breakeven_month/12:.1f})'}")
    print(f"Year {sample_buy.horizon_years} Buyer Exit NW: ${comp[-1].buyer_exit_net_worth:,.2f} (Sell Cost: ${comp[-1].selling_cost:,.2f}, Home Tax: ${comp[-1].home_exit_tax:,.2f}, Side Tax: ${comp[-1].buyer_side_exit_tax:,.2f})")
    print(f"Year {sample_buy.horizon_years} Renter Exit NW: ${comp[-1].renter_exit_net_worth:,.2f} (Cap Gains Tax: ${comp[-1].renter_exit_tax:,.2f})")
    print(f"Year {sample_buy.horizon_years} Buy Exit Advantage: ${comp[-1].buy_exit_advantage:,.2f}")
