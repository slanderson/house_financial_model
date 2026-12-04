# Federal & California Tax Treatment: Income Deductions and Dividend Drag

This document details how federal and California income tax rules affect the ongoing cash flows and investment compounding of both buying and renting *(prior to exit/liquidation taxes such as Section 121 and capital gains at sale)*.

---

## 1. Taxpayer Profile & Inflation Indexing

Let $s \in \{\text{Single}, \text{MFJ}\}$ denote the household filing status and $Y_0$ denote initial gross annual household income. Assuming household income and statutory tax thresholds adjust with general CPI inflation $\pi$ in zero-indexed year $y = \lfloor (k - 1) / 12 \rfloor$:

$$Y_y = Y_0 (1 + \pi)^y$$

A fundamental asymmetry in U.S. and California housing tax law is **which parameters index with $\pi$ and which remain frozen in nominal dollars**:

* **Inflation-Indexed Parameters** (scaled by $(1 + \pi)^y$):
  * Federal & California ordinary income tax bracket thresholds
  * Federal Standard Deduction ($S_{\text{fed}, 0}$: $\$16{,}100$ Single / $\$32{,}200$ MFJ in 2026)
  * California Standard Deduction ($S_{\text{ca}, 0}$: $\$5{,}900$ Single / $\$11{,}800$ MFJ in 2026)
  * Federal Long-Term Capital Gains (LTCG) brackets
* **Frozen Nominal Caps**:
  * Federal Mortgage Interest Deduction acquisition debt cap: $L_{\text{fed}} = \$750{,}000$
  * California Mortgage Interest Deduction acquisition debt cap: $L_{\text{ca}} = \$1{,}000{,}000$
  * Net Investment Income Tax (NIIT) MAGI threshold: $\$200{,}000$ Single / $\$250{,}000$ MFJ
  * California Behavioral Health Services $1\%$ surcharge threshold: $\$1{,}000{,}000$

Because the Standard Deduction grows by $(1 + \pi)^y$ while mortgage interest $I_y$ declines over time, many homeowners stop itemizing and revert to the Standard Deduction several years earlier than static-dollar models predict.

---

## 2. Mortgage Interest Proration & PMI Rules

### 2.1 Acquisition Debt Cap Proration
Under IRS Publication 936 and California FTB rules, when average unpaid principal balance $\bar{B}_y$ during year $y$ exceeds the statutory acquisition debt cap $L$, only the capped fraction of annual interest $I_y$ is deductible:

$$\text{MID}_{\text{fed}, y} = I_y \cdot \min\left(1, \frac{\$750{,}000}{\bar{B}_y}\right), \qquad \text{MID}_{\text{ca}, y} = I_y \cdot \min\left(1, \frac{\$1{,}000{,}000}{\bar{B}_y}\right)$$

*(If $\bar{B}_y = 0$, deductible interest is $0$.)*

### 2.2 Private Mortgage Insurance (PMI) Deductibility
Under current 2026 federal law (OBBBA), qualified PMI is treated as deductible mortgage interest on federal returns—subject to the same acquisition debt proration **and** an AGI phaseout: it phases out by $10\%$ for each $\$1{,}000$ above $\$100{,}000$ AGI and is completely eliminated at $\text{AGI} \ge \$110{,}000$. Thus, for most California homebuyer incomes, deductible PMI is zero.

---

## 3. California State Tax Return (Form 540 — Solved First)

Because federal itemized deductions depend on how much California state income tax each household actually paid, California taxes are computed **first**:

1. **Renter CA Itemized Deduction:** California does not allow deducting state income taxes on Form 540, so the renter claims the CA Standard Deduction:
   $$\text{Ded}_{\text{ca, rent}, y} = S_{\text{ca}, y}$$

2. **Buyer CA Itemized Deduction:** California imposes **no SALT cap** on property taxes ($T_y$ is $100\%$ deductible) and allows up to $\$1{,}000{,}000$ of acquisition debt interest:
   $$\text{Ded}_{\text{ca, buy}, y} = \max\left(S_{\text{ca}, y}, \; \text{MID}_{\text{ca}, y} + T_y\right)$$

Applying California's progressive marginal brackets $\Phi_{\text{ca}, y}(\cdot)$ (nine base rates $1.0\% \text{ to } 12.3\%$ plus the $1.0\%$ surcharge over $\$1{,}000{,}000$) yields exact state income tax liabilities:

$$\text{CATax}_{\text{rent}, y} = \Phi_{\text{ca}, y}(Y_y - \text{Ded}_{\text{ca, rent}, y}), \qquad \text{CATax}_{\text{buy}, y} = \Phi_{\text{ca}, y}(Y_y - \text{Ded}_{\text{ca, buy}, y})$$

---

## 4. Federal Tax Return (Form 1040) & The SALT Cap Window

### 4.1 Federal SALT Cap Dynamics (2026–2029 vs. 2030+)
Under the One Big Beautiful Bill Act (OBBBA) enacted in 2025:
* **Years 2026–2029 ($y \in \{0, 1, 2, 3\}$):** The base SALT cap is $\$40{,}400 \cdot (1.01)^y$, phasing down at $30\%$ of MAGI exceeding $\$505{,}000 \cdot (1.01)^y$, with a permanent floor of $\$10{,}000$:
  $$\text{Cap}_y = \max\left(\$10{,}000, \; \$40{,}400(1.01)^y - 0.30 \cdot \max\left(0, \; Y_y - \$505{,}000(1.01)^y\right)\right)$$
* **2030 Onward ($y \ge 4$):** Unless extended by Congress, the statutory SALT cap reverts to $\$10{,}000$.

### 4.2 Symmetric Comparison of Federal Deductions
A critical subtlety in high-tax states is that **renters also pay California state income tax** ($\text{CATax}_{\text{rent}, y}$). When state income tax alone approaches or exceeds the SALT cap, property taxes provide little or no *incremental* federal SALT benefit—and during 2026–2029, high-income renters may already itemize via SALT alone if $\text{CATax}_{\text{rent}, y} > S_{\text{fed}, y}$:

$$\text{Ded}_{\text{fed, rent}, y} = \max\left(S_{\text{fed}, y}, \; \min\left(\text{CATax}_{\text{rent}, y}, \text{Cap}_y\right)\right)$$

$$\text{Ded}_{\text{fed, buy}, y} = \max\left(S_{\text{fed}, y}, \; \text{MID}_{\text{fed}, y} + \text{PMI}_{\text{ded}, y} + \min\left(\text{CATax}_{\text{buy}, y} + T_y, \text{Cap}_y\right)\right)$$

Applying federal progressive brackets $\Phi_{\text{fed}, y}(\cdot)$ ($10\% \text{ to } 37\%$):

$$\text{FedTax}_{\text{rent}, y} = \Phi_{\text{fed}, y}(Y_y - \text{Ded}_{\text{fed, rent}, y}), \qquad \text{FedTax}_{\text{buy}, y} = \Phi_{\text{fed}, y}(Y_y - \text{Ded}_{\text{fed, buy}, y})$$

*(Notice that solving CA first automatically captures the SALT cross-feedback: every dollar of CA tax saved by buying reduces $\text{CATax}_{\text{buy}, y}$, which frees up SALT room if the household is under $\text{Cap}_y$.)*

### 4.3 Net Annual Buy-Side Tax Shield
$$\text{TaxShield}_y = (\text{FedTax}_{\text{rent}, y} - \text{FedTax}_{\text{buy}, y}) + (\text{CATax}_{\text{rent}, y} - \text{CATax}_{\text{buy}, y})$$

Assuming adjusted payroll withholding, the buyer's effective after-tax monthly housing outlay becomes:

$$\text{Outlay}_{\text{buy, after-tax}, k} = \text{Outlay}_{\text{buy}, k} - \frac{\text{TaxShield}_y}{12}$$

This directly reduces the monthly cash-flow gap $\Delta_k = \text{Outlay}_{\text{buy, after-tax}, k} - \text{Rent}_k$ available for the renter to invest.

---

## 5. Investment Portfolio Dividend Tax Drag & Cost Basis

Both taxable brokerage portfolios ($W_{\text{rent}}$ and $W_{\text{buy}}$) generate an annual dividend yield $q$ (carved out of total annual return $R_m$, not added on top).

Each year, qualified dividends are taxed at the household's marginal investment rate:

$$\tau_{\text{div}, y} = \tau_{\text{LTCG}, y} + 0.038 \cdot \mathbf{1}_{\{Y_y > \text{NIIT}_s\}} + \tau_{\text{ca, marg}, y}$$

*(where California taxes dividends and capital gains as ordinary income without a preferential federal LTCG rate).*

In each discrete month $k$, with pre-tax portfolio return $r_m = (1 + R_m)^{1/12} - 1$ and monthly contribution $c_k \ge 0$:

$$\text{Div}_k = W_{k-1} \cdot \frac{q}{12}, \qquad \text{DivTax}_k = \tau_{\text{div}, y} \cdot \text{Div}_k$$

$$W_k = W_{k-1}(1 + r_m) - \text{DivTax}_k + c_k$$

Crucially, reinvested after-tax dividends step up the portfolio's **cost basis** $\text{Basis}_k$:

$$\text{Basis}_k = \text{Basis}_{k-1} + (\text{Div}_k - \text{DivTax}_k) + c_k$$

so already-taxed dividends are never double-taxed when calculating capital gains upon future liquidation.
