# Client case and product fit (Part 2)

> Educational case study. **Client X is fictional.** Only the portfolio is real: Client X is assumed to hold Portfolio A (weights scaled to a notional US$100k). Every other fact is an assumption listed in [data/client_x_profile.csv](../data/client_x_profile.csv). Product categories are generic; the actual product shelf, fees and eligibility depend on the bank and must be checked with a licensed representative. Not investment, insurance or tax advice.

## Why this part exists

Part 1 diagnoses a portfolio. A relationship manager starts one step earlier and finishes one step later: first the client's situation and needs, then a recommendation that fits them, then a record of why. Singapore's advisory rules follow the same order: [MAS Notice FAA-N16](https://www.mas.gov.sg/regulation/notices/notice-faa-n16) covers know your client, customer knowledge assessment, needs analysis and documentation, and [MoneySense](https://www.moneysense.gov.sg/financial-advisory-process/) describes the financial needs analysis as the foundation of any recommendation.

## 1. Who Client X is (all assumed)

| Item | Assumption |
|---|---|
| Household | Client 38, spouse 36 (part-time), two children aged 5 and 2 |
| Income | S$150k (client) + S$60k (spouse) gross a year |
| Spending | S$9,000 a month, including the mortgage |
| Mortgage | S$800k outstanding, 22 years left, 3.5% (about S$4,350 a month) |
| Cash outside the portfolio | S$45k (5 months of spending) |
| Investments | Portfolio A, about S$129k at an assumed 1.29 SGD per USD |
| Life cover | S$500k term cover through the employer (lost if the client changes job) |

## 2. Needs analysis ([analysis/client_fna.py](../analysis/client_fna.py))

![Needs gaps](../outputs/chart_client_x_needs.png)

| Need | Required | Covered today | Gap | Note |
|---|---|---|---|---|
| Emergency fund | S$54k | S$45k | S$9k | 6 months of spending |
| Children's education | S$307k (future value) | S$33k | S$274k | about S$1,150 a month at an assumed 4% net return |
| Family protection | S$1.67m | S$0.63m | S$1.04m | mortgage + 10 years of other spending + education, less cover and portfolio |

Reading it: the portfolio is the visible part of the plan, but the largest gaps are protection and education. A client conversation should start there.

## 3. Risk profile: the lower of willingness and capacity

| | Score (0-100) | Result |
|---|---|---|
| Willingness (8 questions, [risk_questionnaire.csv](../data/risk_questionnaire.csv)) | 77.5 | Growth |
| Capacity (horizon, dependants, cash, mortgage burden, income stability, existing cover) | 60.0 | Balanced |
| **Final profile** | **60.0** | **Balanced, illustrative drawdown tolerance -20%** |

The client *wants* growth but *can afford* a balanced risk level because of the mortgage, two young children and thin cover. The final profile is the lower of the two. This is the same -20% tolerance used in the portfolio analysis in Part 1. The scoring bands are illustrative, not any bank's methodology.

## 4. Suitability check of the current portfolio

| Check | Result |
|---|---|
| Loss if the market falls 20% (beta method) | 27.6% of the portfolio, about S$35.6k |
| As a share of portfolio plus cash outside it | 20.5% |
| Within the Balanced tolerance of -20%? | **No** |
| IPS limit breaches (Part 1) | 4 (two single stocks, one sector, cash) |

So the current portfolio does not fit the profile. Part 1's recommendation (Option 2, in two steps) brings the market-fall loss to 24.8%, and Option 3 to 21.8%. Neither reaches -20% alone, which is why the conversation is about the whole plan, not only the portfolio.

## 5. Needs mapped to product categories

| Need | Category to discuss | Why it can fit | Main risks and costs | Not suitable when |
|---|---|---|---|---|
| Emergency fund top-up (S$9k) | Savings account, fixed deposit or money-market fund | Instant or near-instant access, capital stability | Low return, rates change | - |
| Goals within 3 years | Short-dated government bills or savings bonds, deposits | Low risk for a short horizon | Return may lag inflation | Horizon is long and growth is the aim |
| Protection gap (about S$1.0m) | Term life cover, plus critical illness cover if affordable | Highest cover per dollar of premium, simple to compare | No cash value, needs health underwriting, premiums must be kept up | The client cannot sustain the premiums |
| Children's education (about S$1,150 a month) | Regular investing into a diversified balanced fund or ETF | Horizon of 13 to 16 years, flexible, diversified | Market risk, fund charges, value can fall near the goal date | Money is needed within 3 years |
| Education, alternative | Savings-type insurance (endowment) | Built-in discipline, some guaranteed element | Low flexibility, surrender loss if stopped early, usually lower expected return | The client may need the money early |
| Core portfolio (fix concentration) | Broad-market fund or ETF core, single stocks capped | Cuts stock-specific risk (SPCX is 21% of value but 38% of risk) | Fees, currency mismatch (USD assets, SGD life) | - |
| Investment-linked policies | Usually not the first tool for a pure protection gap | Can combine cover and investing | Protection and investment charges are bundled, harder to compare | The need is protection only |

**Cross-border point to raise (confirm with a tax adviser).** The portfolio is almost all US-listed. The earlier analysis found 30% US withholding tax on dividends for a Singapore resident and a US$60k estate-tax threshold for non-US persons, and the portfolio is about US$100k. A relationship manager would flag this and discuss alternatives such as funds domiciled outside the US, with the trade-offs in fees, liquidity and tax treatment to be checked.

## 6. How the conversation would run

1. **Know the client.** Goals, horizon, family, income, debts, existing cover, past investing.
2. **Explain what the numbers say.** Start with the largest gaps, then show the portfolio risk in plain words: "two holdings drive about 64% of the risk".
3. **Offer options.** Three paths from gradual to defensive, so the client chooses the pace.
4. **Check suitability.** Does it fit the profile, can the client afford the premiums and monthly savings, are the risks and costs understood?
5. **Document.** The profile, the options shown, what the client chose and why.
6. **Follow up.** Review after a market fall of 10%, a change of job, or a new child.

## 7. Limits of this case

- Client X is fictional, and the facts are assumptions. The scoring rules are illustrative.
- Monthly cash flow is not modelled, so the affordability of premiums plus S$1,150 a month is not tested. A real analysis would test it first.
- CPF, property value, retirement planning, and the spouse's cover are not modelled.
- No specific bank product is recommended here. Product details change and need a licensed representative.
