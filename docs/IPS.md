# Investment Policy Statement (draft)

> Draft for a case study. Items marked **[confirm]** are assumptions to be agreed with the client. Not investment advice.

## 1. Client snapshot

| Item | Draft |
|---|---|
| Client | Retail investor, Singapore resident, early in their career **[confirm]** |
| Base currency | SGD (investments are held in USD) |
| Account | Brokerage margin account at a Singapore broker; no leverage intended |
| Investable assets in scope | Portfolio A, scaled to a notional US$100k |
| Other assets | A high-volatility crypto position held outside the account; amount not disclosed and not modelled in portfolio A |
| Experience | Self-directed investing since at least early 2025; single stocks and a money-market fund |

## 2. Objectives

- **Primary:** long-term capital growth.
- **Secondary:** keep enough liquidity to avoid forced selling.

## 3. Constraints

| Area | Draft |
|---|---|
| Time horizon | 5+ years **[confirm]** |
| Liquidity | Emergency fund of 3-6 months' expenses held outside this account **[confirm]**; the account itself keeps a cash buffer (see limits) |
| Risk capacity | Moderate: income still building, other risky assets outside the account **[confirm]** |
| Risk willingness | Moderate to high **[confirm]**; maximum tolerable drawdown assumed at -20% on this account **[confirm]** |
| Tax | Singapore does not tax most individual capital gains. US dividends carry 30% US withholding tax for Singapore residents, and US-listed assets above US$60k can attract US estate tax for non-US persons (to be reviewed in the recommendation stage) |
| Costs | Fixed minimum fee on sells and a per-dividend processing charge make very small positions expensive |
| Regulatory / product | Direct stocks and ETFs only; no derivatives |

## 4. Policy limits (tested in `analysis/snapshot_metrics.py`)

| Rule | Limit | Why |
|---|---|---|
| Single stock or token | max 10% of total | A single issuer should not decide the outcome |
| Any one sector (equities) | max 30% | Avoid hidden sector concentration |
| Cash / money-market | 5% to 15% | Liquidity buffer without too much cash drag |
| All crypto (scenario B) | max 10% of total wealth | Speculative sleeve cap |

Source of truth: [data/ips_limits.csv](../data/ips_limits.csv).

## 5. Benchmark (draft)

85% S&P 500 (SPY) / 15% USD money-market, consistent with the ranges above **[confirm]**.

## 6. Review process

Review quarterly, or after any deposit, withdrawal or single-position move of more than 5 percentage points.
