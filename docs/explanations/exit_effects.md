# Exit Effects: Selling Friction, Section 121 & Capital Gains Tax

Evaluating a home purchase over a finite holding duration $k$ requires measuring **true spendable after-tax cash upon liquidation**, rather than paper gross equity or unrealized portfolio balances.

---

## 1. Home Selling Friction ($c_{\text{sell}}$)

When liquidating a property at month $k$ for fair market value $V_k$, seller-side transaction costs (real estate broker commissions, California city/county transfer taxes, escrow/title fees, staging, and seller concessions) consume a fraction $c_{\text{sell}}$ of the gross sale price:

$$\text{SellCost}_k = c_{\text{sell}} \cdot V_k$$

Before capital gains taxes, net sale proceeds after retiring the remaining mortgage balance $B_k$ are:

$$\text{Proceeds}_{\text{pre-tax}, k} = V_k - \text{SellCost}_k - B_k$$

Notice that across short holding horizons, the buyer pays **both** Day-0 acquisition closing costs ($c_{\text{close}} V_0$) and exit selling friction ($c_{\text{sell}} V_k$), creating an immediate negative net-worth trough in the early years.

---

## 2. Primary Residence Capital Gains & IRS Section 121

Under **IRS Publication 523**, selling costs directly reduce the amount realized from the sale. Taking initial purchase price $V_0$ as cost basis:

$$\text{Gain}_{\text{home}, k} = \max\left(0, \; (V_k - \text{SellCost}_k) - V_0\right)$$

### The Section 121 Exclusion ($E_s$) & 2-Year Rule
If the homeowner has owned and used the property as a primary residence for at least **2 years** ($k \ge 24$ months), federal and California law allow excluding up to $E_s$ of realized capital gain:

$$E_{\text{single}} = \$250{,}000, \qquad E_{\text{mfj}} = \$500{,}000$$

For sales prior to 24 months ($k < 24$), the exclusion is zero ($E_s = \$0$, absent qualifying hardship exceptions):

$$\text{TaxableGain}_{\text{home}, k} = \max\left(0, \; \text{Gain}_{\text{home}, k} - E_s \cdot \mathbf{1}_{\{k \ge 24\}}\right)$$

Because $E_s$ is fixed in nominal dollars by statute, long-term California home appreciation eventually exceeds the exclusion threshold and generates taxable gains.

---

## 3. Progressive Stacking Tax on Capital Gains

Rather than applying a flat heuristic percentage, exit gains $G > 0$ are **stacked on top of Year-$y$ regular taxable income** so bracket progression into higher tiers is captured accurately:

* **Short-Term Exit ($k \le 12$ months):** Gains are taxed at ordinary Federal brackets ($10\%\text{–}37\%$), plus NIIT ($3.8\%$), plus California ordinary brackets.
* **Long-Term Exit ($k > 12$ months):**
  1. **Federal LTCG Tax:** Stacked above ordinary taxable income $T_{\text{ord}, y}$ across the $0\% / 15\% / 20\%$ LTCG schedule:
     $$\text{FedCapTax} = \Phi_{\text{LTCG}, y}(T_{\text{ord}, y} + G) - \Phi_{\text{LTCG}, y}(T_{\text{ord}, y})$$
  2. **Net Investment Income Tax ($3.8\%$ NIIT):** Applied to investment gains pushing MAGI above the unindexed threshold ($\text{NIIT}_{\text{single}} = \$200{,}000$, $\text{NIIT}_{\text{mfj}} = \$250{,}000$):
     $$\text{NIIT} = 0.038 \cdot \min\left(G, \; \max\left(0, \; (Y_y + G) - \text{NIIT}_s\right)\right)$$
  3. **California State Capital Gains Tax:** California provides **no preferential capital gains rate**; $100\%$ of taxable gain stacks above CA taxable income $T_{\text{ca}, y}$ through California's progressive schedule ($1\%\text{–}12.3\%$ plus the unindexed $1\%$ surcharge above $\$1{,}000{,}000$):
     $$\text{CACapTax} = \Phi_{\text{ca}, y}(T_{\text{ca}, y} + G) - \Phi_{\text{ca}, y}(T_{\text{ca}, y})$$

*(Note: When taxes are enabled and the buyer also holds a side brokerage account $W_{\text{buy}, k} > 0$, both home taxable gain and side-portfolio taxable gain are stacked together onto the buyer's exit-year tax return.)*

---

## 4. Brokerage Liquidation Tax ($W_{\text{rent}, k}$ and $W_{\text{buy}, k}$)

Because reinvested after-tax dividends already step up portfolio cost basis $\text{Basis}_k$ each month, only unrealized price appreciation is taxed upon selling shares:

$$\text{Gain}_{\text{port}, k} = \max\left(0, \; W_k - \text{Basis}_k\right)$$

Using the same Year-$y$ stacking calculation yields $\text{PortExitTax}_k$.

### Behavioral Comparison Option: Lump-Sum vs. Gradual Drawdown
A homeowner selling a house must realize the entire capital gain in **one tax year**. By contrast, a renter holding liquid index funds may either liquidate in a lump sum (symmetric cash parity) or draw down gradually in retirement / hold until a stepped-up basis at death. The model provides a toggle to include or exclude brokerage liquidation taxes at exit.

---

## 5. Terminal Net Liquidation Net Worth

At any candidate holding duration $k \in \{1, \dots, H\}$:

$$\text{NW}_{\text{buy, exit}, k} = \left(V_k - \text{SellCost}_k - B_k - \text{HomeExitTax}_k\right) + \left(W_{\text{buy}, k} - \text{SideExitTax}_k\right)$$

$$\text{NW}_{\text{rent, exit}, k} = W_{\text{rent}, k} - \text{RentExitTax}_k$$

Plotting the **Net Liquidation Advantage** $\text{NW}_{\text{buy, exit}, k} - \text{NW}_{\text{rent, exit}, k}$ across Years $1 \dots H$ reveals the exact holding duration required to recover upfront closing costs and exit friction.
