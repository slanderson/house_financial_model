# Rent vs. Buy Opportunity Cost: Invest the Difference

This document extends the homeownership cash-flow model to incorporate the competing financial path: **renting a comparable property and investing every dollar of initial and ongoing cash savings into a liquid market portfolio**.

---

## 1. Fundamental Principle: Equal Budget Constraint

A valid wealth comparison between buying and renting requires enforcing an **equal out-of-pocket cash budget** across every period $k \in \{0, 1, \dots, n\}$. Both households earn the same income and allocate the exact same total dollars each month between housing and wealth accumulation.

---

## 2. Day-0 Capital Allocation ($k = 0$)

At closing ($k = 0$), the buyer deploys liquid capital equal to the down payment plus upfront closing costs:

$$\text{Cash}_0 = D + C_{\text{close}} = V_0 (d + c_{\text{close}})$$

The renter retains this exact capital and invests it immediately into a liquid portfolio $W_{\text{rent}}$:

$$W_{\text{rent}, 0} = D + C_{\text{close}}, \qquad W_{\text{buy}, 0} = 0$$

Notice that immediately after closing on Day 0:
* Buyer net worth is $V_0 - P = D$ (since $C_{\text{close}}$ is sunk transaction friction).
* Renter net worth is $D + C_{\text{close}}$.

Thus, the buyer starts behind by $-C_{\text{close}}$ and must overcome that initial transaction drag over time.

---

## 3. Monthly Rent Trajectory

Let $\text{Rent}_0$ be the starting monthly rent for a comparable property and $g_{\text{rent}}$ be the annual rent escalation rate. Modeling standard 12-month lease renewals, where $y = \lfloor (k - 1) / 12 \rfloor$ is the zero-indexed year:

$$\text{Rent}_k = \text{Rent}_0 (1 + g_{\text{rent}})^y$$

The entire rent payment $\text{Rent}_k$ is an unrecoverable consumption expense.

---

## 4. Effective Monthly Portfolio Return

Unlike residential mortgage rates (which quote a nominal annual note rate $r_a$ divided linearly by 12), equity index portfolios are evaluated by their **effective annual compound total return (CAGR)**, denoted $R_m$.

To preserve exact annual compounding $(1 + r_m)^{12} = 1 + R_m$, the equivalent monthly portfolio return is:

$$r_m = (1 + R_m)^{1/12} - 1$$

---

## 5. Bidirectional "Two Side-Fund" Cash-Flow Parity

In month $k$, define the housing cash-flow delta as:

$$\Delta_k = \text{Outlay}_{\text{buy}, k} - \text{Rent}_k$$

Both households commit the larger housing outlay $\max(\text{Outlay}_{\text{buy}, k}, \text{Rent}_k)$ to housing + investing combined:

1. **Buying costs more cash ($\Delta_k > 0$, typical during active mortgage years):**
   The renter invests the cash savings $\Delta_k$ into $W_{\text{rent}}$, while the buyer's side portfolio $W_{\text{buy}}$ receives no new contribution:
   $$W_{\text{rent}, k} = (1 + r_m) W_{\text{rent}, k-1} + \Delta_k$$
   $$W_{\text{buy}, k} = (1 + r_m) W_{\text{buy}, k-1}$$

2. **Renting costs more cash ($\Delta_k < 0$, e.g., after rent escalates or after mortgage payoff):**
   The buyer invests the surplus $-\Delta_k = \text{Rent}_k - \text{Outlay}_{\text{buy}, k}$ into their own side portfolio $W_{\text{buy}}$, while the renter adds nothing:
   $$W_{\text{rent}, k} = (1 + r_m) W_{\text{rent}, k-1}$$
   $$W_{\text{buy}, k} = (1 + r_m) W_{\text{buy}, k-1} + (-\Delta_k)$$

### Pre-Tax Algebraic Equivalence to Single-Account Withdrawals
Subtracting the two recurrences yields the portfolio spread $S_k = W_{\text{rent}, k} - W_{\text{buy}, k}$:

$$S_k = (1 + r_m) S_{k-1} + \Delta_k$$

This spread is algebraically identical to maintaining a single renter account and withdrawing $|\Delta_k|$ whenever $\Delta_k < 0$. However, the two-account formulation guarantees $W_{\text{rent}, k} \ge 0$ and $W_{\text{buy}, k} \ge 0$ for all parameter choices (such as $0\%$ down payment) and tracks clean, separate cost bases for future capital gains tax modeling.

---

## 6. Pre-Exit Net Worth & Breakeven Horizon

At the end of month $k$ (prior to selling costs and exit taxes), total wealth on each path is:

$$\text{NW}_{\text{buy}, k} = \underbrace{(V_k - B_k)}_{\text{Home Equity}} + \underbrace{W_{\text{buy}, k}}_{\text{Side Portfolio}}$$

$$\text{NW}_{\text{rent}, k} = W_{\text{rent}, k}$$

The **Buy Net Worth Advantage** at period $k$ is:

$$\text{Adv}_k = \text{NW}_{\text{buy}, k} - \text{NW}_{\text{rent}, k}$$

The **breakeven horizon** is the month (or year) in which buying overtakes renting ($\text{Adv}_k \ge 0$) and remains advantageous through the end of the evaluation window. *(Once selling friction and capital gains taxes are layered on in subsequent steps, this shifts from gross pre-exit wealth to net after-tax liquidation value.)*
