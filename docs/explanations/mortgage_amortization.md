# Fixed-Rate Mortgage Amortization: Mathematical Derivation

This document provides a rigorous derivation of the standard fixed-rate, fully amortizing mortgage loan model in discrete time.

---

## 1. Model Definitions & Assumptions

Let time be indexed by discrete monthly intervals $k \in \{0, 1, 2, \dots, n\}$, where each period represents one calendar month.

### Parameters
* $P \in \mathbb{R}^+$: Initial loan principal borrowed at $k = 0$.
* $r_a \in \mathbb{R}^+$: Nominal annual interest rate (the contract "note rate", e.g., $0.065$ for $6.5\%$). Note that this is the contractual note rate used to compute interest, distinct from the Annual Percentage Rate (APR), which is a regulatory disclosure metric incorporating upfront financing fees.
* $r = \frac{r_a}{12}$: Effective monthly interest rate.
* $n \in \mathbb{N}$: Total duration of the loan in months (e.g., $n = 360$ for a 30-year term).

### Variables at Period $k$
* $M$: Constant monthly total payment (Principal + Interest).
* $B_k$: Outstanding principal balance remaining at the end of period $k$.
* $I_k$: Interest portion of the payment in period $k$.
* $p_k$: Principal reduction portion of the payment in period $k$.

---

## 2. Governing Difference Equation

In residential fixed-rate mortgages in the United States (such as conventional conforming loans governed by Fannie Mae and Freddie Mac), interest accrues discretely on a monthly basis rather than continuously. Under standard monthly accounting (the 30/360 or monthly accrual convention), each month incurs interest equal to the prior month's balance multiplied by the monthly rate $r$.

Between periods $k - 1$ and $k$, interest accrues on the outstanding balance at rate $r$, followed by the payment of constant cash flow $M$. The evolution of the loan balance is governed by a first-order linear difference equation:

$$B_k = (1 + r) B_{k-1} - M, \quad k \in \{1, 2, \dots, n\}$$

with the initial boundary condition:

$$B_0 = P$$

---

## 3. Closed-Form Solution for Balance $B_k$ (Retrospective Formulation)

Expanding the recurrence relation iteratively yields:

$$B_k = P (1 + r)^k - M \sum_{j=0}^{k-1} (1 + r)^j$$

Using the standard identity for a finite geometric series $\sum_{j=0}^{m-1} x^j = \frac{x^m - 1}{x - 1}$ with $x = 1 + r$:

$$\sum_{j=0}^{k-1} (1 + r)^j = \frac{(1 + r)^k - 1}{r}$$

Substituting this identity gives the **retrospective balance formula** at any month $k$, which evaluates the balance looking backward from the initial principal $P$:

$$B_k = P (1 + r)^k - M \frac{(1 + r)^k - 1}{r}$$

---

## 4. Derivation of the Payment Formula ($M$)

A fully amortizing loan enforces the terminal boundary condition that the balance is completely extinguished at month $n$:

$$B_n = 0$$

Setting $k = n$ in the balance equation:

$$0 = P (1 + r)^n - M \frac{(1 + r)^n - 1}{r}$$

Rearranging to isolate $M$:

$$M \frac{(1 + r)^n - 1}{r} = P (1 + r)^n$$

$$M = P \frac{r (1 + r)^n}{(1 + r)^n - 1}$$

Multiplying the numerator and denominator by $(1 + r)^{-n}$ yields the equivalent discount-factor form:

$$M = \frac{P \cdot r}{1 - (1 + r)^{-n}}$$

---

## 5. Payment Decomposition: Principal vs. Interest

Each monthly payment $M$ is partitioned into interest and principal:

$$M = I_k + p_k$$

### 5.1 Interest Payment ($I_k$)
Interest is calculated strictly on the prior period's ending balance:

$$I_k = r \cdot B_{k-1}$$

### 5.2 Principal Repayment ($p_k$)
The portion reducing the debt balance is:

$$p_k = M - I_k = M - r \cdot B_{k-1}$$

#### Theorem: Exponential Growth of Principal Repayment
Principal repayments grow as a geometric progression over time with common ratio $(1 + r)$:

$$p_k = p_1 (1 + r)^{k-1}$$

where $p_1 = M - r P$.

*Proof:*
$$\begin{aligned}
p_k - p_{k-1} &= (M - r B_{k-1}) - (M - r B_{k-2}) \\
&= -r (B_{k-1} - B_{k-2}) \\
&= -r (-p_{k-1}) \\
&= r \cdot p_{k-1}
\end{aligned}$$
Thus, $p_k = (1 + r) p_{k-1}$. By induction, $p_k = p_1 (1 + r)^{k-1}$. $\blacksquare$

---

## 6. Prospective Balance Formulation (Equivalence Proof)

The balance $B_k$ can be evaluated from two perspectives that yield the exact same numerical value for all $k \in \{0, 1, \dots, n\}$:

1. **Retrospective View (Looking Backward):** The accumulated value of the original loan minus the accumulated value of the payments made so far:
   $$B_k = P (1 + r)^k - M \frac{(1 + r)^k - 1}{r}$$

2. **Prospective View (Looking Forward):** The discounted present value of the remaining $(n - k)$ annuity payments:
   $$B_k = \sum_{j=1}^{n-k} \frac{M}{(1 + r)^j} = M \frac{1 - (1 + r)^{-(n - k)}}{r}$$

### Proof of Equivalence
Recall from Section 4 that $P = M \frac{1 - (1 + r)^{-n}}{r}$. Substituting this expression for $P$ into the retrospective formula:

$$\begin{aligned}
B_k &= \left[ M \frac{1 - (1 + r)^{-n}}{r} \right] (1 + r)^k - M \frac{(1 + r)^k - 1}{r} \\
&= \frac{M}{r} \left[ (1 + r)^k - (1 + r)^{-(n - k)} - (1 + r)^k + 1 \right] \\
&= \frac{M}{r} \left[ 1 - (1 + r)^{-(n - k)} \right]
\end{aligned}$$

The two formulations are algebraically identical. The prospective formulation is often computationally advantageous as it avoids evaluating large powers $(1 + r)^k$ for long-dated horizons.

---

## 7. Limiting Behavior

As the monthly interest rate approaches zero ($r \to 0$):

$$\lim_{r \to 0} M = \lim_{r \to 0} P \frac{r (1 + r)^n}{(1 + r)^n - 1} = \frac{P}{n}$$

A zero-interest loan simply divides principal equally across all $n$ periods.
