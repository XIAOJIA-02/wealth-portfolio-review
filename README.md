# Portfolio review: a Singapore retail investor, wealth-management style

> Educational case study. Not investment advice.
> **Portfolio A** uses the weights of a real brokerage account, scaled to a notional US$100k.
> **Scenario B** is **hypothetical**: it adds a crypto sleeve with assumed weights and is *not* anyone's actual holdings.

## What this project does

It treats one retail account the way a relationship manager or investment adviser would when reviewing a client:

1. **Know the client** - write an Investment Policy Statement (IPS) with objectives, constraints and limits ([docs/IPS.md](docs/IPS.md)).
2. **Diagnose the portfolio** - concentration, sector exposure and checks against the IPS limits.
3. **Stress the "what if"** - how a speculative crypto sleeve changes the picture (scenario B).
4. **Recommend and report** - three target allocations, a trade list and a 2-page client report ([PDF](docs/03_client_report.pdf)).

## Headline findings (portfolio A, prices at 25 Nov 2026 close)

![Portfolio A weights](outputs/chart_A_weights.png)

- **Concentrated.** GOOG (33%) and SPCX (21%) are 54% of the portfolio. Eight risk assets behave like about **four** equal-weight holdings (effective number of holdings = 1 / HHI = 4.0).
- **Four breaches of the draft IPS limits:** two single names above the 10% cap (GOOG +23 pp, SPCX +11 pp), one sector above 30% (Communication Services, +3 pp) and cash slightly above the 15% ceiling (17.4%).
- **Single-currency.** Everything is in USD, while the client's life is in SGD.
- **Costs matter at this size.** Sells carry a fixed fee of about US$3.14, and in 2025 per-dividend processing charges took roughly 31% of net dividends.

Full tables: [outputs/metrics_A.csv](outputs/metrics_A.csv), [outputs/limit_checks_A.csv](outputs/limit_checks_A.csv), [outputs/sector_exposure_A.csv](outputs/sector_exposure_A.csv).

## Historical risk (portfolio A, today's weights held constant)

![Risk vs weight](outputs/chart_A_risk_vs_weight.png)

| Measure | Result |
|---|---|
| Annualised volatility | 33.5% (S&P 500 ETF over the same data: 17.6%) |
| Portfolio beta vs SPY | 1.38 |
| Max drawdown of the constant-mix portfolio | -30.4% (window of 115 trading days) |
| 1-day 95% historical VaR | 4.4% of portfolio value |
| Loss if SPY falls 20% (beta method) | -27.6% |
| Replay of the Feb-Apr 2025 selloff (SPY -19.0%) | -24.8% |
| Share of risk from top two holdings | 64% (SPCX 38%, GOOG 26%) |

- SPCX is 21% of value but 38% of risk: it is the most volatile large position (78% annualised, about 5 months of history).
- Both the 20% SPY shock and the 2025 replay breach the draft IPS drawdown tolerance of -20%.
- **Caveats:** SPCX has about 5 months of prices and ANT only 5 trading days, so ANT is proxied by NVDA. Beta stress ignores stock-specific risk. This tests the *current mix* on past prices, not the account's actual track record. Details in [docs/data_and_methods.md](docs/data_and_methods.md).

Tables: [asset_risk_stats.csv](outputs/asset_risk_stats.csv), [risk_contribution_A.csv](outputs/risk_contribution_A.csv), [portfolio_risk_summary_A.csv](outputs/portfolio_risk_summary_A.csv), [stress_tests_A.csv](outputs/stress_tests_A.csv), [data_quality_prices.csv](outputs/data_quality_prices.csv).

## Recommendations (portfolio A)

![Recommendations](outputs/chart_recommendations.png)

| | Today | 1 Gradual | 2 IPS-compliant | 3 Defensive |
|---|---|---|---|---|
| Largest single stock | 33.1% | 20.0% | 10.0% | 8.0% |
| S&P 500 ETF core | 2.9% | 30.2% | 50.4% | 56.0% |
| Cash | 17.4% | 12.0% | 10.0% | 15.0% |
| Volatility | 33.5% | 28.9% | 25.0% | 21.4% |
| Loss if SPY -20% | -27.6% | -26.4% | -24.8% | -21.8% |
| Draft limits breached | 4 | 2 | 0 | 0 |

Suggested path: reach option 2 in two steps (gradual trims, review after a quarter, then complete). Even the compliant mix loses more than the draft -20% tolerance in a 20% market fall, because the remaining stocks are high-beta. That is a client conversation: change the tolerance or the holdings. Trade list: [outputs/recommended_trades.csv](outputs/recommended_trades.csv). Full client report: [docs/03_client_report.pdf](docs/03_client_report.pdf).

## Scenario B: what a crypto sleeve does (hypothetical)

![Scenario B](outputs/chart_B_scenarios.png)

| Crypto share of total | Cash | Largest position | Effective holdings | IPS limit breaches |
|---|---|---|---|---|
| 0% | 17.4% | GOOG 33.1% | 4.0 | 4 |
| 10% | 15.7% | GOOG 29.8% | 5.0 | 3 |
| 20% | 13.9% | GOOG 26.5% | 5.9 | 3 |
| 40% | 10.4% | SOL 20.0% | 6.5 | 5 |
| 60% | 7.0% | SOL 30.0% | 5.3 | 5 |

Reading it: counting positions makes the portfolio look *more* diversified as crypto grows (effective holdings rises), but the largest single risk moves from a mega-cap stock to one token, and the cash buffer shrinks. Position count alone is a poor measure of diversification. Sleeve split assumed: SOL 50% / DOGE 30% / TRUMP 20% ([data/crypto_sleeve_assumption.csv](data/crypto_sleeve_assumption.csv)).

## Part 2: a client case (fictional client, same portfolio)

Part 1 starts from a portfolio. Part 2 starts from a client: a fictional 38-year-old with a mortgage, two young children and Portfolio A as the investment account. It runs the steps a relationship manager follows before recommending anything: needs analysis, risk profile, suitability check, and a map from needs to product *categories*.

![Client X needs gaps](outputs/chart_client_x_needs.png)

| Finding | Result |
|---|---|
| Biggest gaps | Life cover (about S$1.0m), children's education (about S$274k), emergency fund (S$9k) |
| Risk profile | Willingness: Growth. Capacity: Balanced. **Final = lower = Balanced** (illustrative drawdown tolerance -20%) |
| Suitability | Current portfolio loses 27.6% in a 20% market fall, so it does **not** fit the profile |
| Conversation order | Needs and gaps first, then the portfolio, then product categories, then documentation |

Details, product-category table and conversation outline: [docs/04_client_case_and_product_fit.md](docs/04_client_case_and_product_fit.md). All client facts are assumptions ([data/client_x_profile.csv](data/client_x_profile.csv)); no specific bank product is recommended.

## Repository layout

```
data/       scaled weights, draft IPS limits, crypto sleeve assumption (no raw statements)
analysis/   snapshot_metrics.py - concentration, sector exposure, limit checks, charts
            risk_metrics.py     - volatility, drawdown, beta, risk contribution, stress tests
            recommendations.py  - target allocations, trade list, risk comparison
            client_fna.py       - Part 2: needs gaps, risk profile, suitability check (fictional client)
docs/       IPS.md (client profile + limits), data_and_methods.md, 03_client_report (.md/.pdf),
            04_client_case_and_product_fit.md
outputs/    generated charts and tables
```

## Run it

```bash
pip install -r requirements.txt
python analysis/snapshot_metrics.py   # weights only, no price data needed
python analysis/risk_metrics.py       # needs data/private/Price_History.csv (not published)
python analysis/recommendations.py    # same private price file
python analysis/client_fna.py         # Part 2; reads data/ and the Part 1 outputs
```

The price file is a CSV export of daily closes (Google Sheets GOOGLEFINANCE). It is kept out of the repository; the script writes only aggregated results.

## Roadmap

- [x] Historical risk: volatility, drawdown, beta versus SPY, risk contribution (short-history names proxied and flagged)
- [ ] USD/SGD effect on an SGD-based investor
- [x] Stress tests: beta shocks and a Feb-Apr 2025 replay
- [x] Recommended target allocations and a 2-page client report
- [x] Client case: needs analysis, risk profile, suitability check, product-category map (fictional client)
- [ ] Trade-to-position reconciliation checks (middle-office view)

## Data and privacy

Raw broker statements, contract notes and screenshots are **not** in this repository. Only scaled weights are published. See [docs/data_and_methods.md](docs/data_and_methods.md) for sources, method and limitations.
