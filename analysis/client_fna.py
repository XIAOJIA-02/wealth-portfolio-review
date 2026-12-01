"""Client X: financial needs analysis (FNA), risk profile and needs gaps.

Client X is FICTIONAL. The only link to the real account is the portfolio: Client X is assumed to
hold Portfolio A (weights scaled to a notional US$100k). All other facts are assumptions in
data/client_x_profile.csv, labelled as such. Scoring rules are illustrative, not any bank's.

Run:  python analysis/client_fna.py        (needs only the CSVs in data/ and outputs/)
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "outputs"
P = pd.read_csv(DATA / "client_x_profile.csv").set_index("key")["value"]
num = lambda k: float(P[k])
Q = pd.read_csv(DATA / "risk_questionnaire.csv")

# ---------- 1. Risk profile = LOWER of willingness and capacity ----------
willingness = Q.score_1_to_5.sum() / (5 * len(Q)) * 100

gross_month = (num("client_gross_income") + num("spouse_gross_income")) / 12
r, n = num("mortgage_rate") / 12, num("mortgage_years_left") * 12
mortgage_pmt = num("mortgage_outstanding") * r / (1 - (1 + r) ** -n)
dsr = mortgage_pmt / gross_month * 100                        # mortgage payment / gross household income
cash_months = num("cash_outside_portfolio") / num("household_monthly_spending")
ages = [int(x) for x in str(P["children_ages"]).split(";")]
yrs_to_first_goal = num("education_start_age") - max(ages)

def band(x, cuts, scores):                                    # first cut that x is below
    for c, s in zip(cuts, scores):
        if x < c: return s
    return scores[-1]

cap = {
 "Horizon to first big goal (years)": (yrs_to_first_goal, 5 if yrs_to_first_goal >= 15 else 4 if yrs_to_first_goal >= 10 else 3 if yrs_to_first_goal >= 5 else 2),
 "Dependants (spouse + children)": (len(ages) + 1, 1 if len(ages) >= 2 else 3),
 "Cash outside portfolio (months of spending)": (cash_months, 5 if cash_months >= 6 else 4 if cash_months >= 4 else 3 if cash_months >= 3 else 2 if cash_months >= 1 else 1),
 "Mortgage payment / gross income (%)": (dsr, band(dsr, [15, 25, 35, 45], [5, 4, 3, 2, 1])),
 "Income stability (employee, one main earner)": ("assumed", 3),
}

# protection need (needs approach) - also used for the capacity score
non_mortgage_year = (num("household_monthly_spending") - mortgage_pmt) * 12
usd_sgd = num("usd_sgd")
portfolio_sgd = num("portfolio_usd") * usd_sgd

def fv(pv, rate, yrs): return pv * (1 + rate) ** yrs
edu = []
for age in ages:
    yrs = num("education_start_age") - age
    edu.append((age, yrs, fv(num("education_cost_per_child_today"), num("education_inflation"), yrs)))
edu_need_fv = sum(e[2] for e in edu)
need_gross = num("mortgage_outstanding") + non_mortgage_year * num("income_replacement_years") + edu_need_fv
available = num("existing_term_life_cover") + portfolio_sgd
protection_gap = need_gross - available
cover_ratio = num("existing_term_life_cover") / need_gross * 100
cap["Existing life cover / total need (%)"] = (cover_ratio, 5 if cover_ratio >= 90 else 4 if cover_ratio >= 70 else 3 if cover_ratio >= 50 else 2 if cover_ratio >= 25 else 1)

capacity = sum(v[1] for v in cap.values()) / (5 * len(cap)) * 100
final = min(willingness, capacity)
BANDS = [(25, "Conservative", -10), (45, "Moderately conservative", -15), (65, "Balanced", -20),
         (85, "Growth", -30), (101, "Aggressive", -40)]
lab = lambda s: next((b[1], b[2]) for b in BANDS if s < b[0])
w_lab, c_lab, f_lab = lab(willingness), lab(capacity), lab(final)

rows = [("Willingness score (0-100)", round(willingness, 1), w_lab[0], "from risk_questionnaire.csv"),
        ("Capacity score (0-100)", round(capacity, 1), c_lab[0], "from client facts")]
rows += [(f"  capacity factor: {k}", round(v[0], 1) if isinstance(v[0], float) else v[0], f"{v[1]}/5", "") for k, v in cap.items()]
rows += [("FINAL profile (lower of the two)", round(final, 1), f_lab[0], f"illustrative max drawdown tolerance {f_lab[1]}%")]
pd.DataFrame(rows, columns=["item", "value", "result", "note"]).to_csv(OUT / "client_x_risk_profile.csv", index=False)

# ---------- 2. Needs gaps ----------
ef_target = num("emergency_fund_months") * num("household_monthly_spending")
ef_gap = ef_target - num("cash_outside_portfolio")
ret = num("assumed_net_return_education")
edu_existing_fv = fv(num("existing_education_savings"), ret, edu[0][1])      # all earmarked to the older child
m = ret / 12
def pmt(target, years): return target * m / ((1 + m) ** (years * 12) - 1)
edu_older_gap = max(edu[0][2] - edu_existing_fv, 0)
edu_monthly = pmt(edu_older_gap, edu[0][1]) + pmt(edu[1][2], edu[1][1])
edu_gap = edu_need_fv - edu_existing_fv

needs = pd.DataFrame([
    ("Emergency fund", ef_target, num("cash_outside_portfolio"), ef_gap, f"{num('emergency_fund_months'):.0f} months of spending"),
    ("Children's education (future value)", edu_need_fv, edu_existing_fv, edu_gap, f"needs about S${edu_monthly:,.0f}/month at {ret:.0%} net return"),
    ("Family protection (life cover)", need_gross, available, protection_gap, "mortgage + income replacement + education, less cover and portfolio"),
], columns=["need", "required_sgd", "covered_sgd", "gap_sgd", "note"])
needs["covered_pct"] = (needs.covered_sgd / needs.required_sgd * 100).round(0)
needs.round(0).to_csv(OUT / "client_x_needs.csv", index=False)

# ---------- 3. Suitability check of the CURRENT portfolio (links to the portfolio analysis) ----------
beta = float(pd.read_csv(OUT / "portfolio_beta_A.csv").iloc[0, 0])
loss20 = -float(pd.read_csv(OUT / "stress_tests_A.csv").set_index("scenario").loc["SPY -20%"].iloc[0])
loss_sgd = portfolio_sgd * loss20 / 100
suit = pd.DataFrame([
    ("Portfolio value (SGD)", round(portfolio_sgd)),
    ("Loss if the market falls 20% (% of portfolio)", loss20),
    ("Loss if the market falls 20% (SGD)", round(loss_sgd)),
    ("Loss as % of portfolio + cash outside it", round(loss_sgd / (portfolio_sgd + num("cash_outside_portfolio")) * 100, 1)),
    ("Illustrative tolerance of the FINAL profile (%)", f_lab[1]),
    ("Current portfolio within tolerance?", "NO" if -loss20 < f_lab[1] else "YES"),
], columns=["item", "value"])
suit.to_csv(OUT / "client_x_suitability_check.csv", index=False)

# ---------- chart: share of each need already covered ----------
BLUE, ORANGE, INK, INK2 = "#257de0", "#f47230", "#191919", "#666666"
plt.rcParams.update({"font.family": "DejaVu Sans"})
d = needs.sort_values("covered_pct")
fig, ax = plt.subplots(figsize=(8.2, 3.6), dpi=170)
cov = (d.covered_sgd / d.required_sgd).clip(0, 1) * 100
ax.barh(d.need, cov, color=BLUE, height=0.5, label="Covered today")
ax.barh(d.need, 100 - cov, left=cov, color=ORANGE, height=0.5, label="Gap", edgecolor="white", linewidth=2)
for i, (c, g) in enumerate(zip(cov, d.gap_sgd)):
    ax.text(101, i, f"S${g/1000:,.0f}k gap", va="center", fontsize=9, color=INK)
ax.set_xlim(0, 125); ax.set_xticks([0, 50, 100]); ax.set_xticklabels(["0%", "50%", "100% of need"], color=INK2, fontsize=9)
for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0, labelsize=9.5, labelcolor=INK)
fig.text(0.015, 0.95, "Client X (fictional): the biggest gaps are protection and education", fontsize=12, fontweight="bold", color=INK, va="top")
fig.text(0.015, 0.88, "Share of each need already covered. All client facts are assumptions.", fontsize=8.5, color=INK2, va="top")
ax.legend(frameon=False, loc="lower right", fontsize=8.5, ncol=2, bbox_to_anchor=(1.0, -0.28))
fig.tight_layout(rect=(0, 0, 1, 0.84)); fig.savefig(OUT / "chart_client_x_needs.png"); plt.close(fig)

print(pd.read_csv(OUT / "client_x_risk_profile.csv").to_string(index=False)); print(); print(needs.round(0).to_string(index=False)); print(); print(suit.to_string(index=False))
print(f"\nmortgage payment S${mortgage_pmt:,.0f}/month; non-mortgage spending S${non_mortgage_year:,.0f}/yr; education FV by child: {[(a, y, round(f)) for a, y, f in edu]}")
