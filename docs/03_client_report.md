---
title: "Portfolio Review - Client A"
subtitle: "Case study | Notional portfolio US$100,000 | Prices at 25 Nov 2026 close"
---

*Educational case study based on the weights of a real brokerage account, scaled to a notional US$100,000. Not investment advice.*

## 1. Where you stand

Your account holds seven stocks, one index ETF and a money-market balance. Three facts matter most:

- **It is concentrated.** Alphabet (33%) and SpaceX (21%) are 54% of the portfolio. The eight risky holdings behave like about four equal-sized ones.
- **It moves more than the market.** Annualised volatility is about 33%, against 18% for the S&P 500 ETF over the same period, and the portfolio beta is 1.38. If the S&P 500 fell 20%, this mix would be expected to fall about 28%.
- **It breaks four of the limits we drafted together:** two single stocks above 10% (Alphabet, SpaceX), one sector above 30% (communication services), and cash slightly above 15% (17.4%).

SpaceX is 21% of your money but about 38% of your risk, because it is the most volatile large holding (about 78% a year, from only five months of price history).

## 2. Three ways forward

| | Today | 1 Gradual | 2 IPS-compliant | 3 Defensive |
|------------------------------|----------|----------|---------------|-----------|
| Largest single stock | 33.1% | 20.0% | 10.0% | 8.0% |
| S&P 500 ETF (diversified core) | 2.9% | 30.2% | 50.4% | 56.0% |
| Cash / money-market | 17.4% | 12.0% | 10.0% | 15.0% |
| Volatility (annualised) | 33.5% | 28.9% | 25.0% | 21.4% |
| Loss if S&P 500 falls 20% | -27.6% | -26.4% | -24.8% | -21.8% |
| Loss in a repeat of Feb-Apr 2025 | -24.8% | -23.5% | -22.2% | -19.7% |
| Limits breached (of 4 types) | 4 | 2 | 0 | 0 |

![](../outputs/chart_recommendations.png){width=4.6in}

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

## 3. Suggested path

**Move to option 2 in two steps.** Do the *Gradual* trades first, review after one quarter, then complete the move. Option 2 meets every draft limit and cuts volatility by a quarter while keeping your largest ideas (Alphabet 10%, SpaceX 8%, Tesla 8%).

Trades for option 2 (US$ at the notional size, before rounding to whole shares): sell Alphabet 23,100, SpaceX 12,800, Intel 2,900, Tesla 1,300; use 7,400 of the cash balance; buy S&P 500 ETF 47,500. Four sells cost about US$13 in fixed fees at this broker.

**Choose option 3** if you really cannot accept more than a 20% fall: it is the only mix that stays near that tolerance. The trade-off is a smaller share in your highest-conviction holdings.

## 4. Points to discuss

- **Tolerance vs holdings.** With high-beta stocks, a -20% limit is hard to meet in a 20% market fall. Either the tolerance or the holdings have to give.
- **Fixed sell fee (about US$3.14).** Immaterial at this size, but a reason not to trade small positions often.
- **Tax.** Singapore generally does not tax individuals' capital gains, but frequent trading can be treated differently. US dividends carry 30% withholding. US-listed holdings above US$60,000 can attract US estate tax for non-US persons; an Ireland-domiciled index fund is a common alternative. *To be confirmed with a tax adviser.*
- **Margin account.** Keep borrowing at zero; a margin call forces selling at the worst time.
- **Other assets.** High-volatility assets held outside this account are not modelled. A hypothetical scenario with a crypto sleeve is in the repository (scenario B) and is not anyone's actual holding.
- **Review** quarterly, or after any deposit, withdrawal or position move above 5 points.

## 5. Method and limits

Risk figures use daily prices since 3 Jan 2025 and today's weights held constant. SpaceX has about five months of history and Anthropic only five trading days, so Anthropic is proxied by NVIDIA. Stress losses use beta and ignore stock-specific risk. Past prices do not predict future returns. Full method: `docs/data_and_methods.md`.
