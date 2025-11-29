

# **Strategic Equity Compensation Planning: A Comprehensive Analysis for California Startup Employees (2025-2030)**

## **Executive Strategic Overview**

The financial landscape for startup employees in California has undergone a profound transformation following the legislative watershed of 2025\. With the enactment of the "One Big Beautiful Bill Act" (OBBBA), the tax environment governing equity compensation—specifically Incentive Stock Options (ISOs) and Non-Qualified Stock Options (NSOs)—has shifted from a regime of temporary uncertainty to one of permanent, albeit complex, structural adjustments. For the equity-holding employee, the period between 2025 and 2030 represents a critical window for wealth maximization, defined by the interplay of solidified federal tax brackets, expanded deductions, and the persistent, rigorous taxation enforced by the State of California.

This report provides an exhaustive technical analysis of the mechanisms required to model, calculate, and optimize the exercise of stock options. It addresses the nuanced decision matrix between early and delayed exercise, rigorous modeling of the Alternative Minimum Tax (AMT) crossover point, and the divergent treatment of Qualified Small Business Stock (QSBS) at the federal and state levels. The analysis proceeds from the premise that tax efficiency is not merely about minimizing immediate liability, but about maximizing net after-tax asset value over a multi-year horizon, necessitating a dual-track planning approach that accounts for both the OBBBA’s federal mandates and the California Franchise Tax Board’s (FTB) unique statutory requirements.

## **The Legislative Framework: Federal and State Divergence (2025-2030)**

To construct a robust model for equity exercise, one must first map the fiscal terrain. The 2025 tax year is pivotal, as it marks the permanence of the seven-bracket federal income tax system and the introduction of specific inflation-adjustment mechanisms that will influence tax liability through 2030\.

### **Federal Tax Architecture under the OBBBA**

The One Big Beautiful Bill Act, signed into law on July 4, 2025, effectively codified the temporary provisions of the 2017 Tax Cuts and Jobs Act (TCJA) while introducing significant modifications intended to reshape the tax base.1 The most consequential immediate impact for high-income earners—a demographic that encompasses most successful startup employees—is the permanence of the top marginal income tax rate at 37%.3 This rate applies to taxable income exceeding $626,350 for single filers and $751,600 for married couples filing jointly in 2025\.3

This stability offers a distinct advantage for long-term modeling. Unlike the pre-2025 environment, where the threat of a reversion to a 39.6% top rate loomed, planners can now project tax liabilities with greater certainty. However, the OBBBA introduced a nuanced inflation adjustment mechanism. For the years 2026 through 2030, the legislation mandates a 4% inflation adjustment for the bottom two tax brackets (10% and 12%) and a 2.3% adjustment for the higher brackets.5 This differential indexing effectively creates a "bracket creep" for high earners, as the thresholds for the 32%, 35%, and 37% brackets will rise slower than inflation, gradually pulling more real income into higher tax strata.

**Table 1: 2025 Federal Ordinary Income Tax Brackets**

| Tax Rate | Single Filers (Taxable Income) | Married Filing Jointly (Taxable Income) | Head of Household (Taxable Income) |
| :---- | :---- | :---- | :---- |
| **10%** | $0 – $11,925 | $0 – $23,850 | $0 – $17,000 |
| **12%** | $11,926 – $48,475 | $23,851 – $96,950 | $17,001 – $64,850 |
| **22%** | $48,476 – $103,350 | $96,951 – $206,700 | $64,851 – $103,350 |
| **24%** | $103,351 – $197,300 | $206,701 – $394,600 | $103,351 – $197,300 |
| **32%** | $197,301 – $250,525 | $394,601 – $501,050 | $197,301 – $250,500 |
| **35%** | $250,526 – $626,350 | $501,051 – $751,600 | $250,501 – $626,350 |
| **37%** | $626,351+ | $751,601+ | $626,351+ |
| Source: 3 |  |  |  |

For startup employees, the implications of these brackets are profound when considering Non-Qualified Stock Options (NSOs). The spread at exercise for NSOs is treated as ordinary income. A significant exercise event can easily propel a mid-level engineer into the 35% or 37% bracket, necessitating immediate tax withholding and estimated payments.

### **The California Tax Reality**

While federal law has moved toward lower rates and higher standard deductions, California maintains a highly progressive tax structure that significantly dilutes the net value of equity compensation. For the 2025 tax year, California imposes nine income tax brackets, with a top marginal rate of 12.3% on income exceeding approximately $721,318 for married joint filers.7 However, the analysis must also account for the **Mental Health Services Act (MHSA)** surcharge. This 1% tax applies strictly to taxable income in excess of $1 million, effectively creating a top state marginal rate of **13.3%**.8

Crucially, California does not conform to the federal preferential treatment for long-term capital gains. Whether an asset is held for one year or ten, the gain is taxed as ordinary income at the state level.10 This divergence creates a massive "tax wedge" for California residents. While a federal strategy might prioritize holding assets to achieve the 20% capital gains rate (plus 3.8% NIIT), the California liability remains fixed at up to 13.3%, meaning the combined marginal tax rate on "tax-advantaged" long-term capital gains for a high earner in California is approximately **37.1%** (23.8% Federal \+ 13.3% State).

**Table 2: 2025 California Effective Tax Rates (Single Filer Estimates)**

| Income Range | Base Rate |
| :---- | :---- |
| $0 – $10,756 | 1% |
| $10,757 – $25,499 | 2% |
| $25,500 – $40,245 | 4% |
| $40,246 – $55,866 | 6% |
| $55,867 – $70,606 | 8% |
| $70,607 – $360,659 | 9.3% |
| $360,660 – $432,787 | 10.3% |
| $432,788 – $1,000,000 | 11.3% or 12.3%\* |
| Over $1,000,000 | 13.3% (Includes 1% MHSA) |
| Source: 7 |  |

The modeling of equity exercises in California must therefore assume that state taxes will consume roughly one-eighth of all gross proceeds, a factor that significantly increases the "cost of exercise" and the liquidity required to hold shares.

### **Strategic Implications of OBBBA Deductions**

The OBBBA introduces several novel deductions effective from 2025 to 2028, aimed at specific income classes. These include the deductibility of tips ("No Tax on Tips"), overtime pay ("No Tax on Overtime"), and car loan interest.12 While politically significant, these provisions are largely irrelevant for the typical equity-compensated startup employee due to aggressive income phase-outs. The overtime deduction, for instance, phases out for taxpayers with Modified Adjusted Gross Income (MAGI) over $150,000 ($300,000 for joint filers).13 Given that base salaries for engineers and executives in California startups frequently exceed these thresholds—even before accounting for the phantom income from option exercises—these deductions should be excluded from high-level tax modeling to avoid underestimating liability.

However, the expansion of the **State and Local Tax (SALT) deduction** is highly material. The OBBBA raises the SALT cap from the previous $10,000 limit to **$40,000** for individual filers ($80,000 joint implications implied but capped per return mechanics) starting in 2025\.14 This creates a substantial deduction opportunity for California residents who pay high property and state income taxes. However, this benefit is also means-tested: the deduction limit begins to phase out for taxpayers with MAGI exceeding $500,000.15

**Insight:** This phase-out creates a "deduction cliff." An employee exercising NSOs that push their income from $400,000 to $600,000 not only incurs higher marginal rates but also loses up to $30,000 in SALT deductions ($40,000 cap reverting toward $10,000). This effectively increases the marginal tax rate on that specific tranche of income, a phenomenon often described as the "phantom marginal rate."

## **Equity Instrument Mechanics: Lifecycle and Tax Events**

To effectively model the decision to exercise, one must deconstruct the lifecycle of the two primary equity instruments: Non-Qualified Stock Options (NSOs) and Incentive Stock Options (ISOs). While they share the same economic underlying—the right to purchase stock at a fixed price—their interaction with the OBBBA and California tax code differs radically.

### **Non-Qualified Stock Options (NSOs)**

NSOs are the default form of equity compensation when grants do not meet the strict statutory requirements of ISOs. They are characterized by their simplicity and their immediate tax impact.

Upon **grant**, there is typically no tax event, assuming the exercise price is set at the fair market value (FMV) of the stock (avoiding IRC Section 409A penalties).17 The **vesting** of NSOs also does not trigger a tax event. The critical moment is the **exercise**. At this point, the spread—the difference between the FMV on the exercise date and the strike price—is classified as ordinary wage income.

For a California employee, this classification as "wages" mandates immediate withholding. Employers are required to withhold federal income tax (often at the supplemental rate of 22% for amounts under $1 million, or 37% for amounts over) and state income tax.18 However, because the supplemental rate of 22% is far below the marginal rate of a high earner (35% or 37%), a "withholding gap" frequently occurs. An employee exercising a large block of NSOs may receive a paycheck with 22% withheld, only to discover at tax time that they owe an additional 15% plus penalties for underpayment of estimated tax.

**Strategic Note:** California treats NSO income as sourced to the state based on the workdays performed in California during the vesting period. Moving out of California *after* vesting but *before* exercise does not eliminate the state tax liability on the portion of the spread attributable to the California service period.

### **Incentive Stock Options (ISOs)**

ISOs are a creature of the tax code designed to encourage employee ownership by allowing for tax deferral and conversion of ordinary income into capital gains.

Like NSOs, **grant** and **vesting** are non-taxable events. The divergence occurs at **exercise**. For regular federal tax purposes, exercising an ISO is not a taxable event. The employee acquires the stock without reporting income on their 1040\. However, the spread at exercise is an "adjustment" for the **Alternative Minimum Tax (AMT)**.19 This creates a parallel tax reality where the employee may owe substantial taxes (AMT) despite having received no cash and having no regular tax liability.

The "Holy Grail" of ISO planning is the **Qualifying Disposition**. If the employee holds the shares for more than two years from the date of grant *and* more than one year from the date of exercise, the eventual sale is taxed entirely as long-term capital gains.10

**Table 3: Comparative Tax Impact of ISO vs. NSO Exercise**

| Event Stage | Non-Qualified Stock Option (NSO) | Incentive Stock Option (ISO) |
| :---- | :---- | :---- |
| **Grant** | No Tax | No Tax |
| **Vesting** | No Tax | No Tax |
| **Exercise** | **Taxable:** Spread taxed as Ordinary Income (Fed \+ CA). Payroll taxes apply. | **Fed Regular:** No Tax. **Fed AMT:** Spread is AMT preference item. **CA Tax:** Spread is AMT preference item. |
| **Sale (Qualifying)** | Capital Gains on appreciation post-exercise. | Long-Term Capital Gains on entire gain (Sale Price \- Strike). |
| **Sale (Disqualifying)** | N/A | Spread taxed as Ordinary Income; remaining gain as Capital Gains. |

The structural advantage of the ISO is the potential to avoid the 37% federal ordinary rate and pay only the 20% capital gains rate (plus 3.8% NIIT). However, this advantage is constantly threatened by the AMT, which acts as a "clawback" mechanism for high-spread exercises.

## **The Alternative Minimum Tax (AMT) Labyrinth**

For the period 2025-2030, the Alternative Minimum Tax represents the single greatest complexity for California startup employees. The OBBBA has fundamentally altered the federal AMT landscape, while California’s non-conformity creates a "double hazard" of liability.

### **Federal AMT Mechanics under OBBBA**

The AMT is calculated by taking the regular taxable income, adding back certain deductions (like the standard deduction), and adding "preference items"—most notably, the spread on ISO exercises. This yields the Alternative Minimum Taxable Income (AMTI). An exemption is subtracted, and the remainder is taxed at 26% (up to a threshold) or 28%.

The OBBBA made the increased AMT exemption amounts from the TCJA permanent, but critically, it reverted the **phase-out thresholds** to 2018 levels and increased the **phase-out rate**.

* **2025 Exemption Amount:** $88,100 for Single filers; $137,000 for Married Filing Jointly.20  
* **Phase-Out Threshold:** $500,000 for Single filers; $1,000,000 for Joint filers.1  
* **Phase-Out Rate:** 50 cents for every dollar of AMTI over the threshold (increased from 25 cents).15

**Implication of the 50% Phase-Out:** This change makes the AMT exemption disappear twice as fast for high earners. A single engineer with $200,000 salary and a $400,000 ISO spread has $600,000 in AMTI. This is $100,000 over the phase-out threshold. Under the new 50% rule, their exemption is reduced by $50,000 ($100k \* 0.50). The exemption effectively vanishes completely once AMTI reaches approximately $676,200 for single filers ($500k threshold \+ $88,100 / 0.5).

This creates a "danger zone" between $500,000 and $700,000 of AMTI where the marginal AMT rate spikes. Mathematically, losing 50 cents of exemption for every dollar earned adds a "phantom surcharge" to the statutory 28% rate, pushing the effective marginal AMT rate to **42%** (28% rate \+ (28% \* 0.50 phase-out)). This effective rate is *higher* than the top regular bracket of 37%, meaning that for income in this specific band, it is often mathematically impossible to avoid AMT if ISOs are involved.

### **California AMT: The Non-Conformity Trap**

California operates a separate AMT system that does not mirror the federal changes.

* **Rate:** A flat **7%**.21  
* **Exemption:** California law is explicit: "California does not offer an AMT exemption" in the federal sense of a large standard deduction against AMT. Instead, it uses a complex exemption credit system that phases out rapidly.21  
* **Structure:** Unlike federal AMT which allows a credit for prior year AMT (the Minimum Tax Credit), California’s recovery mechanism for AMT is notoriously slower and more restrictive, often leading to what practitioners call "stranded AMT credits."

The interaction of these two systems means a California employee exercises ISOs and faces two distinct AMT calculations. It is common for an employee to owe no Federal AMT (due to high regular tax from salary) but still owe California AMT because the state's 7% rate applies to a broader base of income without the same exemption buffer.

### **The Dual Basis Tracking Requirement**

Because ISOs are taxed differently for regular and AMT purposes, the taxpayer effectively holds the stock with two different cost bases.

1. **Regular Tax Basis:** Equal to the strike price paid.  
2. **AMT Basis:** Equal to the FMV at the time of exercise.

When the stock is eventually sold in a qualifying disposition, the taxpayer will report a large capital gain for regular tax purposes (Sale Price \- Strike Price) and a smaller capital gain (or even a loss) for AMT purposes (Sale Price \- FMV at Exercise). This difference results in a negative adjustment on Form 6251 in the year of sale, which *should* theoretically allow the taxpayer to recoup the AMT paid in previous years via the Minimum Tax Credit.

However, the speed of this recoupment is limited by the difference between the taxpayer's Regular Tax and their Tentative Minimum Tax in the sale year. If the Regular Tax is only slightly higher than TMT, the credit is released in a trickle, potentially taking decades to fully recover the "prepaid" AMT.

## **Modeling the Crossover Point: The Strategic Algorithm**

The "Crossover Point" is the precise number of ISO shares one can exercise without triggering an AMT liability that exceeds the regular tax liability. It is the "free lunch" of ISO exercise.

To model this for 2025-2030, we must solve for the point where:

$$\\text{Regular Tax Liability} \= \\text{Tentative Minimum Tax (TMT)}$$  
The calculation is iterative because the AMT exemption amount ($E$) is a function of AMTI itself (due to the phase-out).

**The Algorithm:**

1. Calculate Regular Tax ($T\_{reg}$):

   $$T\_{reg} \= \\text{Function}(\\text{Salary} \+ \\text{Bonus} \+ \\text{Other Income} \- \\text{Deductions})$$

   Note: Use the 2025 brackets (Table 1). Deduct SALT up to $40k if eligible.  
2. Calculate Base AMTI ($I\_{amt}$):

   $$I\_{amt} \= \\text{Regular Taxable Income} \+ \\text{Standard Deduction} \+ \\text{SALT Deduction Add-back}$$  
3. Determine Maximum Allowable TMT:  
   Since we want to avoid paying extra tax, we set Max TMT equal to Regular Tax.

   $$\\text{Max TMT} \= T\_{reg}$$  
4. Solve for Allowable Spread ($S$):  
   The TMT is calculated as:

   $$\\text{TMT} \= (\\text{AMTI} \- \\text{Exemption}) \\times 26\\%$$

   Where $\\text{AMTI} \= I\_{amt} \+ S$ (Spread).  
   And $\\text{Exemption} \= \\text{Base Exemption} \- 0.50 \\times (\\text{AMTI} \- \\text{PhaseOutThreshold})$ (assuming we are in the phase-out range).  
   Substituting and solving for $S$ allows the employee to determine exactly how much spread they can absorb.

**Hypothetical Model for a Senior Engineer (Single):**

* **Salary:** $220,000  
* **Regular Tax (approx):** \~$45,000 (effective rate \~20.5%)  
* **Target TMT:** $45,000.  
* **Reverse Engineering:** To have a TMT of $45k, the AMTI (after exemption) must be roughly $173,000 ($45,000 / 0.26).  
* **Exemption Availability:** At $220k income \+ spread, the exemption ($88,100) is fully available (income \< $500k).  
* **Allowable AMTI:** $173,000 (taxable) \+ $88,100 (exemption) \= $261,100.  
* **Current AMTI Base:** $220,000 \+ $16,100 (Standard Deduction add-back) \= $236,100.  
* **Resulting "Free" Spread:** $261,100 \- $236,100 \= **$25,000**.

**Insight:** This engineer can exercise ISOs generating roughly $25,000 of spread without paying any incremental federal tax. Exercising beyond this amount triggers AMT at 26% on the surplus. This "free" bucket is small because the standard deduction add-back consumes much of the gap between the Regular and AMT rates.

## **QSBS and Section 1202: The Federal Shield and California Gap**

Qualified Small Business Stock (QSBS) under Section 1202 offers the most potent tax incentive in the federal code: a 100% exclusion of capital gains up to the greater of $10 million or 10x the original basis.

### **Eligibility and Mechanics**

To qualify, the stock must be:

1. Issued by a domestic C-Corporation with gross assets under $50 million.  
2. Acquired at original issuance (not secondary).  
3. Held for at least 5 years.

For startup employees, the clock on the 5-year holding period typically begins at **vesting**. However, utilizing an **Early Exercise** strategy coupled with a **Section 83(b) election** is critical. Filing the 83(b) election within 30 days of exercise tells the IRS to treat the unvested shares as owned by the taxpayer from the date of *transfer* (grant/exercise date).24

**Strategic Value:** If an employee receives a grant in 2025 and early exercises immediately with an 83(b) election, the 5-year clock starts in 2025\. The shares will be QSBS-eligible in 2030\. If the employee waits for a 4-year vesting schedule, the final tranche of shares won't begin their 5-year clock until 2029, delaying QSBS eligibility for that tranche until 2034\.

### **The California "Gotcha"**

The critical failure point in many California tax plans is the assumption that QSBS applies at the state level. **It does not.** California Revenue and Taxation Code Section 18152.5, which mirrored federal QSBS, was effectively invalidated by the *Cutler* decision due to unconstitutional domestic sourcing requirements. Consequently, the FTB currently treats all QSBS gains as ordinary income.10

Therefore, a $10 million gain that is tax-free federally (0% tax) will still generate a California tax bill of approximately **$1.33 million** (13.3%). This liability is unavoidable for residents. The only mitigation strategy is to establish residency in a state with no income tax (e.g., Nevada, Texas, Washington) *before* the sale occurs. However, California's "source rule" for stock options creates a complexity here: gains from NSOs are sourced to where the work was performed, regardless of current residency. Gains from QSBS (which are capital gains by definition) generally follow the taxpayer's residency at the time of sale. Thus, converting an NSO to a capital asset (via early exercise) is the *only* way to potentially sever the California tax tether upon moving.

## **Strategic Scenarios: 2025-2030**

To synthesize these rules into actionable advice, we examine three distinct strategic archetypes.

### **Scenario A: The "Early Bird" (Early Exercise in 2025\)**

* **Profile:** New hire in 2025\. Grant of 50,000 shares. Strike $0.05. FMV $0.05.  
* **Strategy:** Exercise 100% of shares immediately. File 83(b) election.  
* **Cost:** $2,500 (50k \* $0.05).  
* **Tax Impact:**  
  * **Spread:** $0.  
  * **Regular Tax:** $0.  
  * **AMT:** $0.  
  * **Basis:** $2,500.  
* **2030 Outcome (Exit at $10.00/share):**  
  * **Gain:** $497,500.  
  * **Federal Tax:** $0 (QSBS exclusion applies).  
  * **California Tax:** \~$66,000 (13.3% of gain).  
* **Net After-Tax:** \~$431,500.  
* **Analysis:** This is the optimal outcome. The risk is limited to the $2,500 capital deployed.

### **Scenario B: The "Conservative Vest" (Delayed Exercise)**

* **Profile:** Same hire. Waits to vest.  
* **2029 (Full Vest):** FMV is now $5.00.  
* **Strategy:** Exercise and hold for 1 year to get LTCG.  
* **Spread:** $4.95 \* 50,000 \= $247,500.  
* **Tax Impact:**  
  * **If NSO:** $247,500 added to wages. Taxed at \~35% Fed \+ \~9.3% CA. Immediate bill of \~$110,000.  
  * **If ISO:** $247,500 added to AMTI. This likely pushes the employee into the AMT zone. They owe \~28% Fed AMT \+ 7% CA AMT on phantom income. Bill of \~$86,000.  
* **2030 Outcome (Exit at $10.00/share):**  
  * **Sale:** $500,000.  
  * **Fed Tax:** Long-Term Capital Gains (20% \+ 3.8% NIIT) on the appreciation ($5 to $10).  
  * **QSBS:** **Not eligible** (held \< 5 years).  
* **Analysis:** The delayed exercise results in a massive upfront cash requirement to pay taxes on phantom income, and forfeits the 0% QSBS rate.

### **Scenario C: The "Cashless Trap" (Exercise at Exit)**

* **Profile:** Same hire. Waits until IPO/Sale in 2030 to exercise.  
* **Strategy:** Cashless exercise (sell to cover).  
* **Tax Impact:**  
  * Entire gain ($10.00 \- $0.05) is Ordinary Income.  
  * **Fed Tax:** 37% (Top Bracket).  
  * **CA Tax:** 13.3% (Top Bracket).  
  * **FICA:** 1.45% \+ 0.9% Additional Medicare.  
* **Total Effective Rate:** \>52%.  
* **Net After-Tax:** \<$240,000.  
* **Analysis:** By failing to exercise early, the employee loses nearly half the value of the equity to taxes compared to Scenario A.

## **Risk Mitigation and Liquidity Management**

While early exercise offers superior math, it introduces **Capital Risk**. The cash used to purchase the stock is at risk of total loss if the startup fails. This risk must be weighed against the tax savings.

The "Golden Handcuffs" of Valuation:  
As a company grows, the FMV (409A valuation) rises. This increases the cost of exercise and the associated tax liability. A common trap occurs when an employee wants to leave the company but cannot afford the tax bill to exercise their vested ISOs (which typically must be exercised within 90 days of termination).

* **Mitigation:** The "Crossover Point" strategy (exercising small amounts annually that stay under the AMT radar) acts as a hedge, slowly building a position of owned shares without triggering a liquidity crisis.

The 83(b) Procedural Risk:  
The IRS is unforgiving regarding the 30-day deadline for Section 83(b) elections. There is no relief for late filings. The OBBBA did not change this.

* **Requirement:** The election must be mailed via certified mail with return receipt requested. A copy must be provided to the employer. A copy should be attached to the California state return.25

## **Conclusion**

The 2025-2030 tax environment under the OBBBA presents a dichotomy: federal stability with lower regular rates and permanent QSBS incentives, contrasted against a volatile AMT landscape and California's unyielding high-tax regime.

For the California startup employee, the data overwhelmingly supports an **Early Exercise** strategy for new grants, contingent on the ability to absorb the capital risk. This approach leverages the 83(b) election to bypass the spread-based taxation of both NSOs and ISOs and secures the QSBS shield against federal capital gains tax.

For those managing mature grants, the strategy shifts to **Precision Modeling**. By utilizing the "Crossover Point" methodology—specifically accounting for the OBBBA’s accelerated 50% AMT phase-out—employees can systematically harvest equity while neutralizing the AMT threat. The era of "wait and see" is over; in the high-stakes arena of California equity compensation, active tax management is the only path to preserving wealth.

#### **Works cited**

1. Alternative Minimum Tax (AMT) \- Carta, accessed November 29, 2025, [https://carta.com/learn/equity/stock-options/taxes/amt/](https://carta.com/learn/equity/stock-options/taxes/amt/)  
2. One Big Beautiful Bill Explained: Stinson LLP Law Firm, accessed November 29, 2025, [https://www.stinson.com/newsroom-publications-one-big-beautiful-bill-explained](https://www.stinson.com/newsroom-publications-one-big-beautiful-bill-explained)  
3. New tax laws 2025: Tax brackets and deductions \- U.S. Bank, accessed November 29, 2025, [https://www.usbank.com/wealth-management/financial-perspectives/financial-planning/tax-brackets.html](https://www.usbank.com/wealth-management/financial-perspectives/financial-planning/tax-brackets.html)  
4. 2025 Tax Brackets and Federal Income Tax Rates | Tax Foundation, accessed November 29, 2025, [https://taxfoundation.org/data/all/federal/2025-tax-brackets/](https://taxfoundation.org/data/all/federal/2025-tax-brackets/)  
5. 2026 Tax Brackets and Federal Income Tax Rates | Tax Foundation, accessed November 29, 2025, [https://taxfoundation.org/data/all/federal/2026-tax-brackets/](https://taxfoundation.org/data/all/federal/2026-tax-brackets/)  
6. 2025 Federal Income Tax Brackets and Other 2025 Tax Rules \- Bipartisan Policy Center, accessed November 29, 2025, [https://bipartisanpolicy.org/explainer/2025-federal-income-tax-brackets-and-other-2025-tax-rules/](https://bipartisanpolicy.org/explainer/2025-federal-income-tax-brackets-and-other-2025-tax-rules/)  
7. State Individual Income Tax Rates and Brackets, 2025 \- Tax Foundation, accessed November 29, 2025, [https://taxfoundation.org/data/all/state/state-income-tax-rates/](https://taxfoundation.org/data/all/state/state-income-tax-rates/)  
8. California State Taxes: What You'll Pay in 2025, accessed November 29, 2025, [https://states.aarp.org/california/state-tax-guide](https://states.aarp.org/california/state-tax-guide)  
9. California State Income Tax Guide \- The TurboTax Blog \- Intuit, accessed November 29, 2025, [https://blog.turbotax.intuit.com/income-tax-by-state/california-105369/](https://blog.turbotax.intuit.com/income-tax-by-state/california-105369/)  
10. Exercising Stock Options in California: A Guide for Employees \- ESO Fund, accessed November 29, 2025, [https://www.esofund.com/blog/exercising-stock-options-in-california](https://www.esofund.com/blog/exercising-stock-options-in-california)  
11. 2025 California and Federal Income Tax Brackets, accessed November 29, 2025, [https://sweeneymichel.com/blog/2025-california-federal-income-tax-brackets](https://sweeneymichel.com/blog/2025-california-federal-income-tax-brackets)  
12. One, Big, Beautiful Bill Act: Tax deductions for working Americans and seniors \- IRS, accessed November 29, 2025, [https://www.irs.gov/newsroom/one-big-beautiful-bill-act-tax-deductions-for-working-americans-and-seniors](https://www.irs.gov/newsroom/one-big-beautiful-bill-act-tax-deductions-for-working-americans-and-seniors)  
13. One, Big, Beautiful Bill provisions | Internal Revenue Service, accessed November 29, 2025, [https://www.irs.gov/newsroom/one-big-beautiful-bill-provisions](https://www.irs.gov/newsroom/one-big-beautiful-bill-provisions)  
14. How the 'One Big Beautiful Bill' reshapes SALT planning \- Thomson Reuters, accessed November 29, 2025, [https://tax.thomsonreuters.com/blog/how-the-one-big-beautiful-bill-reshapes-salt-planning/](https://tax.thomsonreuters.com/blog/how-the-one-big-beautiful-bill-reshapes-salt-planning/)  
15. FAQ: The One Big Beautiful Bill, Explained \- Tax Foundation, accessed November 29, 2025, [https://taxfoundation.org/research/all/federal/one-big-beautiful-bill-act-tax-changes/](https://taxfoundation.org/research/all/federal/one-big-beautiful-bill-act-tax-changes/)  
16. SALT Deduction Changes in the One Big Beautiful Bill Act \- Bipartisan Policy Center, accessed November 29, 2025, [https://bipartisanpolicy.org/explainer/salt-deduction-changes-in-the-one-big-beautiful-bill-act/](https://bipartisanpolicy.org/explainer/salt-deduction-changes-in-the-one-big-beautiful-bill-act/)  
17. Topic no. 427, Stock options | Internal Revenue Service, accessed November 29, 2025, [https://www.irs.gov/taxtopics/tc427](https://www.irs.gov/taxtopics/tc427)  
18. 2025 California Employer's Guide (DE 44\) Rev. 51 (1-25) \- EDD, accessed November 29, 2025, [https://edd.ca.gov/siteassets/files/pdf\_pub\_ctr/de44.pdf](https://edd.ca.gov/siteassets/files/pdf_pub_ctr/de44.pdf)  
19. 2025 AMT Calculator for ISO Stock Options \- ESO Fund, accessed November 29, 2025, [https://www.esofund.com/amt-calculator](https://www.esofund.com/amt-calculator)  
20. What is the Alternative Minimum Tax? (Updated for 2025\) \- Harness Wealth, accessed November 29, 2025, [https://www.harness.co/articles/what-is-amt-alternative-minimum-tax/](https://www.harness.co/articles/what-is-amt-alternative-minimum-tax/)  
21. California's Alternative Minimum Tax | Robert Hall & Associates, accessed November 29, 2025, [https://www.roberthalltaxes.com/news/californias-alternative-minimum-tax-amt-in-2025/](https://www.roberthalltaxes.com/news/californias-alternative-minimum-tax-amt-in-2025/)  
22. One Big Beautiful Bill Act Implements Significant Tax Package, accessed November 29, 2025, [https://www.calt.iastate.edu/post/one-big-beautiful-bill-act-implements-significant-tax-package](https://www.calt.iastate.edu/post/one-big-beautiful-bill-act-implements-significant-tax-package)  
23. 2024 Instructions for Schedule P (540) Alternative Minimum Tax and Credit Limitations, accessed November 29, 2025, [https://www.ftb.ca.gov/forms/2024/2024-540-p-instructions.html](https://www.ftb.ca.gov/forms/2024/2024-540-p-instructions.html)  
24. The Importance of 83(b) Elections for Qualified Small Business Stock, accessed November 29, 2025, [https://www.hansonbridgett.com/Publications/articles/220809-7010-qsbs](https://www.hansonbridgett.com/Publications/articles/220809-7010-qsbs)  
25. Why Should You File a “Section 83(b) election”? \- Cooley GO, accessed November 29, 2025, [https://www.cooleygo.com/what-is-a-section-83b-election/](https://www.cooleygo.com/what-is-a-section-83b-election/)  
26. Do I need to file IRS Form 83(b) election with my California State Tax returns?, accessed November 29, 2025, [https://ttlc.intuit.com/community/state-taxes/discussion/do-i-need-to-file-irs-form-83-b-election-with-my-california-state-tax-returns/00/1348876](https://ttlc.intuit.com/community/state-taxes/discussion/do-i-need-to-file-irs-form-83-b-election-with-my-california-state-tax-returns/00/1348876)