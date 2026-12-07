# Expanded Homeownership Financial Model: Cash Flows, Friction & Equity

This document extends the discrete-time mortgage model to a complete homeownership cash-flow and balance-sheet framework. It details initial acquisition capital, discrete recurrence relations under arbitrary annual overpayments, California Proposition 13 property tax dynamics, Private Mortgage Insurance (PMI) termination, and home equity trajectories.

---

## 1. Acquisition Capital & Initial State

Let the primary anchor of the transaction be the **Home Purchase Price** $V_0 \in \mathbb{R}^+$.

### 1.1 Down Payment and Loan Principal
The buyer commits down payment capital $D \in \mathbb{R}^+$ defined either as a nominal dollar amount or as a fraction $d \in (0, 1)$ of purchase price:

$$D = d \cdot V_0$$

The loan principal $P$ borrowed at period $k = 0$ is:

$$P = V_0 - D = V_0 (1 - d)$$

The initial Loan-to-Value (LTV) ratio is:

$$\text{LTV}_0 = \frac{P}{V_0} = 1 - d$$

### 1.2 Upfront Purchase Closing Costs ($C_{\text{close}}$)
Sunk upfront transaction costs (lender underwriting/origination, lender's title insurance, buyer's share of escrow fees, appraisal, inspections, recording fees, and any buyer-paid transfer taxes—excluding prepaid property tax and insurance escrows, which are already counted in Month-1 ongoing outlays) are modeled as a percentage $c_{\text{close}}$ of purchase price:

$$C_{\text{close}} = c_{\text{close}} \cdot V_0$$

*(In Santa Clara County, sellers customarily pay owner's title insurance and county transfer taxes, and Sunnyvale/Cupertino have no municipal transfer tax, so true sunk buyer closing costs on a $1.5M–$2.0M home typically run $\approx 0.75\% - 1.25\%$.)*

The total liquid capital required to close the transaction on Day 0 is:

$$\text{Initial Cash Outlay} = D + C_{\text{close}} = V_0 (d + c_{\text{close}})$$

---

## 2. Dynamic Mortgage Recurrence with Overpayment

Let $r_a$ be the annual note rate, $r = \frac{r_a}{12}$ be the monthly interest rate, and $n$ be the contractual term in months (e.g., $n = 360$).

### 2.1 Contractual Baseline Payment ($M$)
The required contractual monthly payment (Principal + Interest) is determined at origination and remains invariant to overpayments:

$$M = P \cdot \frac{r (1 + r)^n}{(1 + r)^n - 1}$$

### 2.2 Annual Overpayments Split Uniformly
Let $X_y \ge 0$ denote the total additional principal prepayment budgeted for year $y \in \mathbb{N}^+$. The monthly overpayment in month $k \in \{1, \dots, n\}$, where $y = \lfloor (k - 1) / 12 \rfloor + 1$, is:

$$x_k = \frac{X_y}{12}$$

### 2.3 Governing Balance Recurrence
Between months $k - 1$ and $k$, interest is computed strictly on prior unpaid principal $B_{k-1}$. The total payment received is $M + x_k$, where $100\%$ of $x_k$ accelerates debt amortization:

$$\begin{aligned}
I_k &= r \cdot B_{k-1} \\
p_k &= (M - I_k) + x_k \\
B_k &= B_{k-1} - p_k = (1 + r) B_{k-1} - (M + x_k)
\end{aligned}$$

with initial condition $B_0 = P$.

### 2.4 Terminal Boundary Condition & Early Payoff ($N_{\text{payoff}}$)
If $x_k > 0$, the loan balance reaches zero prior to contractual month $n$. The effective loan termination month is:

$$N_{\text{payoff}} = \min \{ k \in \mathbb{N} \mid B_k \le 0 \}$$

For all subsequent periods $k > N_{\text{payoff}}$, debt service terminates:

$$M_k = 0, \quad x_k = 0, \quad I_k = 0, \quad p_k = 0, \quad B_k = 0$$

In the boundary payoff month $k = N_{\text{payoff}}$, the final payment is clamped to exact principal remaining plus accrued interest: $p_k = B_{k-1}$ and $I_k = r B_{k-1}$.

---

## 3. Private Mortgage Insurance (PMI)

Under the federal Homeowners Protection Act of 1998 (HPA), conventional mortgages with initial down payment $d < 0.20$ ($\text{LTV}_0 > 0.80$) incur monthly PMI.

Let $r_{\text{pmi}}$ be the annual PMI premium rate (typically $0.3\% \le r_{\text{pmi}} \le 1.0\%$). Monthly PMI is:

$$\text{PMI}_k = \begin{cases}
\dfrac{r_{\text{pmi}} \cdot P}{12} & \text{if } B_{k-1} > 0.80 \cdot V_0 \\
0 & \text{if } B_{k-1} \le 0.80 \cdot V_0
\end{cases}$$

PMI is a purely unrecoverable friction; it provides no equity or credit toward loan payoff.

---

## 4. Property Appreciation & California Proposition 13

### 4.1 Market Value Trajectory ($V_k$)
Assuming a continuous compound annual home price appreciation rate $g_v$:

$$V_k = V_0 (1 + g_v)^{k / 12}$$

At annual discrete milestones $y \in \mathbb{N}$:

$$V_y = V_0 (1 + g_v)^y$$

### 4.2 California Proposition 13 Assessed Value ($A_y$)
Under Article XIII A of the California Constitution (Proposition 13):
1. Assessed value at acquisition is set to purchase price: $A_0 = V_0$.
2. Annual reassessments are legally capped at the California CPI or $2.0\%$, whichever is lower:

$$A_y = V_0 (1 + \min(g_v, 0.02))^y \approx V_0 (1 + 0.02)^y$$

### 4.3 Property Tax Bill ($T_y$) & Decaying Effective Tax Rate
With effective ad valorem tax rate $\tau$ (county $1.0\%$ plus local bond assessments, typically $\tau \approx 1.15\% - 1.25\%$):

$$T_y = \tau \cdot A_y = \tau \cdot V_0 (1 + 0.02)^y$$

The monthly property tax cash flow in month $k$ is $\text{Tax}_k = \frac{T_y}{12}$.

#### Theorem: Effective Tax Rate Decay
Because market value $V_y$ typically compounds at $g_v > 2\%$, the effective tax rate as a proportion of current fair market value strictly decays over time:

$$\tau_{\text{effective}}(y) = \frac{T_y}{V_y} = \tau \cdot \left( \frac{1.02}{1 + g_v} \right)^y$$

$$\lim_{y \to \infty} \tau_{\text{effective}}(y) = 0 \quad (\text{for } g_v > 0.02)$$

---

## 5. Ongoing Operational Ownership Friction

In addition to debt service and property tax, ownership incurs recurring operational cash outflows:

### 5.1 Homeowners Insurance ($\text{Ins}_k$)
Starting from base annual premium $\text{Ins}_0$ inflating at annual rate $g_{\text{ins}}$:

$$\text{Ins}_y = \text{Ins}_0 (1 + g_{\text{ins}})^y, \quad \text{Ins}_k = \frac{\text{Ins}_y}{12}$$

### 5.2 HOA Dues ($\text{HOA}_k$)
For townhome/condo communities, base monthly dues $\text{HOA}_0$ escalate at annual rate $g_{\text{hoa}}$:

$$\text{HOA}_y = \text{HOA}_0 (1 + g_{\text{hoa}})^y$$

### 5.3 Maintenance & CapEx Reserve ($\text{Maint}_k$)
Capital expenditure and maintenance requirements are modeled as an annual percentage $m$ of current monthly home market value $V_k$:

$$\text{Maint}_k = \frac{m \cdot V_k}{12}$$

*(Note: For high-land-value Silicon Valley townhomes where the HOA covers the exterior envelope, roof, and grounds, interior CapEx plus an amortized special-assessment buffer is typically $m \approx 0.45\% - 0.60\%$; for standalone single-family homes, $m \approx 0.75\% - 1.25\%$ depending on the land-to-structure value ratio.)*

---

## 6. Synthesis: Monthly Cash Flow & Equity Trajectories

### 6.1 Total Monthly Cash Outlay
The total liquid cash required in month $k$ is:

$$\text{Outlay}_k = M_k + x_k + \text{PMI}_k + \text{Tax}_k + \text{Ins}_k + \text{HOA}_k + \text{Maint}_k$$

### 6.2 Cash Outlay Decomposition: Equity vs. Unrecoverable Friction
Every dollar spent in month $k$ partitions into two distinct categories:

$$\text{Outlay}_k = p_k + \text{Friction}_k$$

* **Wealth Accumulation (Debt Reduction):**
  $$p_k = (M_k - I_k) + x_k$$

* **Unrecoverable Ownership Friction:**
  $$\text{Friction}_k = I_k + \text{PMI}_k + \text{Tax}_k + \text{Ins}_k + \text{HOA}_k + \text{Maint}_k$$

### 6.3 Gross Home Equity Trajectory ($\text{Equity}_k$)
At any discrete period $k$, the owner's net equity in the property is the spread between market value and outstanding debt:

$$\text{Equity}_k = V_k - B_k$$

Expanding this reveals the dual compounding engine of leveraged real estate:

$$\text{Equity}_k = \underbrace{V_0 (1 + g_v)^{k / 12}}_{\text{Asset Appreciation}} - \underbrace{B_k}_{\text{Amortizing Debt}}$$
