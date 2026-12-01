# Data and methods

## Sources (kept private, not in this repository)

- Monthly statements from a Singapore broker, Nov 2025 to Oct 2026, and the 2025 annual dividend statement.
- Contract notes for trades on 5, 6, 10, 18, 19, 20 and 24 Nov 2026.
- App screenshots: holdings and transaction history (27 Nov 2026) and the cash-sweep balance.

## How the weights were built

1. Positions come from the broker app snapshot taken on 27 Nov 2026 (quantity, last price). The app's last prices equal the **25 Nov 2026 US close** (26 Nov was a US holiday), so weights are as of that close.
2. Cash is the money-market fund balance from the app's cash page.
3. Weights = market value / total, rounded to 0.1 pp, then scaled to a notional US$100k.

## Reconciliation

Positions were rebuilt independently from trades using the **average-cost method** (the broker's own method) and compared with the broker's holdings. All eight positions reconcile on quantity and average cost. Every November purchase from 5 Nov onward is confirmed by a broker contract note (one earlier INTC trade, 10 shares on 17 Nov, still comes from an app screenshot). Checking the contract notes also corrected two dates: one purchase had been dated a day early, and a placeholder date for another (9 shares) was replaced by the real trade date. Quantities and average costs did not change. The implied cash balance matches the broker's figure within US$8.4 (about 0.2%), consistent with money-market income accrued in November.

Other data-quality observations:

- Statements and the app show **settlement** dates; contract notes show the **trade** date, one business day earlier.
- The statement's own "realised P/L" line stayed at 0.00 even in months with sells, so realised P/L has to be computed from trades.

## Price data (private, not published)

Daily closes from 3 Jan 2025 to 27 Nov 2026 via Google Sheets `GOOGLEFINANCE`, exported as CSV. Cleaning applied by `analysis/risk_metrics.py`: Excel serial dates converted to dates, weekend rows removed, and rows where all six long-history prices repeat the previous day dropped (2 found). The final row (27 Nov, partial) is excluded by the common-date rule. 14 daily moves above 15% were kept but flagged for review.

## Metrics

- **HHI** = sum of squared weights over risk assets (cash excluded, re-normalised). **Effective number of holdings** = 1 / HHI.
- **Sector** uses an assumed classification (see `sector_assumed` in the data file), equities only.
- **Volatility** = standard deviation of daily log returns x sqrt(252). **Beta** = covariance with SPY / variance of SPY.
- **Constant-mix portfolio** = today's weights applied to past daily returns (cash earns 0). It answers "how would this mix have behaved", not "what did the account earn".
- **Risk contribution** = weight x (covariance row x weights) / portfolio variance; contributions sum to 100%.
- **Stress** = portfolio beta x SPY shock, plus a replay of the SPY peak-to-trough between Feb and Apr 2025 using each stock's own move; SPCX (not listed then) uses beta x SPY move, ANT uses NVDA.
- **Limit checks** compare weights with [data/ips_limits.csv](../data/ips_limits.csv).

## Scenario B assumptions

- The crypto share of total wealth is a free parameter (0%, 10%, 20%, 40%, 60%); portfolio A is shrunk proportionally.
- The sleeve split (SOL 50 / DOGE 30 / TRUMP 20) is an assumption, not a holding.
- Nothing in scenario B is a statement about the author's actual crypto position.

## Limitations

- A snapshot, not a performance record: the account's stock book was mostly built from September 2026, so realised returns are too short to be meaningful.
- SPCX has about 5 months of prices and ANT 5 trading days, so risk figures are indicative. ANT is proxied by NVDA in the portfolio statistics.
- The sector map and policy limits are judgement calls for the case.
