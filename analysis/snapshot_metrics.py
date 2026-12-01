"""Snapshot analysis: concentration, sector exposure and IPS limit checks.

Needs only portfolio weights - no price history. Run:  python analysis/snapshot_metrics.py
Writes CSVs and two charts into ../outputs.

Portfolio A  = real account weights, scaled to a notional US$100k.
Scenario B   = HYPOTHETICAL: A is shrunk and a crypto sleeve (assumed split) is added.
               The crypto weights are assumptions, not actual holdings.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA, OUT = ROOT / "data", ROOT / "outputs"
OUT.mkdir(exist_ok=True)

# colours: validated categorical slots 1-3 (blue, orange, aqua) + neutral gray for cash in the ranked chart
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#9c9c9c"
INK, INK2, SURFACE = "#191919", "#666666", "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.facecolor": SURFACE, "figure.facecolor": SURFACE})

a = pd.read_csv(DATA / "portfolio_a_weights.csv")
limits = pd.read_csv(DATA / "ips_limits.csv").set_index("rule")["limit_pct"].to_dict()
sleeve = pd.read_csv(DATA / "crypto_sleeve_assumption.csv")


def hhi_risk_assets(df):
    """Herfindahl index over risk assets only (cash excluded, weights re-normalised). 1/HHI = effective number of holdings."""
    risk = df[df.asset_class != "cash"]
    w = risk.weight_pct / risk.weight_pct.sum()
    h = float((w ** 2).sum())
    return h, 1 / h


def check_limits(df):
    """Compare weights (percent of total) with the draft IPS limits. Returns one row per test."""
    rows = []
    for _, r in df[df.asset_class.isin(["equity", "crypto"])].iterrows():
        rows.append(("single_name_max_pct", r.ticker, r.weight_pct, limits["single_name_max_pct"]))
    sec = df[df.asset_class == "equity"].groupby("sector_assumed").weight_pct.sum()  # equities only; crypto has its own cap
    for name, w in sec.items():
        rows.append(("sector_max_pct", name, w, limits["sector_max_pct"]))
    cash = df.loc[df.asset_class == "cash", "weight_pct"].sum()
    rows.append(("cash_max_pct", "Cash", cash, limits["cash_max_pct"]))
    rows.append(("cash_min_pct", "Cash", cash, limits["cash_min_pct"]))
    crypto = df.loc[df.asset_class == "crypto", "weight_pct"].sum()
    rows.append(("crypto_max_pct", "Crypto (total)", crypto, limits["crypto_max_pct"]))
    out = pd.DataFrame(rows, columns=["rule", "item", "weight_pct", "limit_pct"])
    is_min = out.rule.str.endswith("min_pct")
    out["breach"] = (out.weight_pct < out.limit_pct) & is_min | (out.weight_pct > out.limit_pct) & ~is_min
    out["gap_pp"] = (out.weight_pct - out.limit_pct).round(1)
    return out


# ---------- Portfolio A ----------
h, n_eff = hhi_risk_assets(a)
risk = a[a.asset_class != "cash"].sort_values("weight_pct", ascending=False)
metrics = pd.DataFrame([
    ("Holdings (risk assets)", len(risk)),
    ("Largest position %", f"{risk.iloc[0].ticker} {risk.iloc[0].weight_pct:.1f}"),
    ("Top-2 share of total %", round(risk.weight_pct.head(2).sum(), 1)),
    ("Cash / money-market %", a.loc[a.asset_class == "cash", "weight_pct"].sum()),
    ("HHI (risk assets)", round(h, 3)),
    ("Effective number of holdings", round(n_eff, 1)),
], columns=["metric", "value"])
metrics.to_csv(OUT / "metrics_A.csv", index=False)
sector = a.groupby("sector_assumed").weight_pct.sum().sort_values(ascending=False).round(1).reset_index()
sector.to_csv(OUT / "sector_exposure_A.csv", index=False)
chk_a = check_limits(a.assign(asset_class=a.asset_class))
chk_a = chk_a[chk_a.rule != "crypto_max_pct"]
chk_a.to_csv(OUT / "limit_checks_A.csv", index=False)

# ---------- Scenario B ----------
rows, chk_b_all = [], []
for c in [0, 10, 20, 40, 60]:
    s = c / 100
    b = a.copy(); b["weight_pct"] = b.weight_pct * (1 - s)
    tok = pd.DataFrame({"ticker": sleeve.token, "name": sleeve.token, "asset_class": "crypto", "sector_assumed": "Crypto",
                        "weight_pct": sleeve.share_of_crypto_sleeve_pct / 100 * c})
    b = pd.concat([b, tok[tok.weight_pct > 0]], ignore_index=True)
    hh, ne = hhi_risk_assets(b)
    chk = check_limits(b); chk["crypto_share_pct"] = c; chk_b_all.append(chk)
    big = b[b.asset_class != "cash"].sort_values("weight_pct", ascending=False).iloc[0]
    rows.append(dict(crypto_share_pct=c,
                     stocks_etf_pct=round(b[b.asset_class.isin(["equity", "etf"])].weight_pct.sum(), 1),
                     cash_pct=round(b[b.asset_class == "cash"].weight_pct.sum(), 1),
                     crypto_pct=round(b[b.asset_class == "crypto"].weight_pct.sum(), 1),
                     largest_position=f"{big.ticker} {big.weight_pct:.1f}%",
                     effective_holdings=round(ne, 1),
                     limit_breaches=int(chk.breach.sum())))
scen = pd.DataFrame(rows)
scen.to_csv(OUT / "scenarios_B.csv", index=False)
pd.concat(chk_b_all).to_csv(OUT / "limit_checks_B.csv", index=False)

# ---------- Chart 1: ranked bars ----------
top2 = risk.weight_pct.head(2).sum()
d = a.sort_values("weight_pct", ascending=True)
fig, ax = plt.subplots(figsize=(8, 4.8), dpi=200)
colors = [GRAY if ac == "cash" else BLUE for ac in d.asset_class]
ax.barh(d.ticker, d.weight_pct, height=0.5, color=colors, edgecolor=SURFACE, linewidth=2)
for y, (w, t) in enumerate(zip(d.weight_pct, d.ticker)):
    ax.text(w + 0.6, y, f"{w:.1f}%", va="center", ha="left", fontsize=9, color=INK)
ax.set_xlim(0, 40); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
ax.tick_params(axis="y", length=0, labelsize=9.5, labelcolor=INK)
fig.text(0.04, 0.95, f"Two holdings are {top2:.0f}% of the portfolio", fontsize=13, fontweight="bold", color=INK, ha="left")
fig.text(0.04, 0.905, "Portfolio A - share of total, prices at 25 Nov 2026 close, scaled to a notional US$100k. Gray = cash (money-market fund).",
         fontsize=8.5, color=INK2, ha="left")
fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.04)
fig.savefig(OUT / "chart_A_weights.png"); plt.close(fig)

# ---------- Chart 2: stacked scenarios ----------
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
labels = [f"{c}% crypto" for c in scen.crypto_share_pct][::-1]
series = [("Stocks & ETF", scen.stocks_etf_pct[::-1].values, BLUE, "#ffffff"),
          ("Cash (MMF)", scen.cash_pct[::-1].values, AQUA, INK),
          ("Crypto (SOL / DOGE / TRUMP)", scen.crypto_pct[::-1].values, ORANGE, INK)]
left = [0.0] * len(labels)
for name, vals, col, txt in series:
    ax.barh(labels, vals, left=left, height=0.5, color=col, edgecolor=SURFACE, linewidth=2, label=name)
    for i, (v, l) in enumerate(zip(vals, left)):
        if v >= 6: ax.text(l + v / 2, i, f"{v:.0f}%", va="center", ha="center", fontsize=8.5, color=txt)
    left = [l + v for l, v in zip(left, vals)]
ax.set_xlim(0, 100); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
ax.tick_params(axis="y", length=0, labelsize=9.5, labelcolor=INK)
leg = ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, fontsize=8.5, labelcolor=INK)
fig.text(0.04, 0.95, "Hypothetical: a crypto sleeve squeezes the cash buffer", fontsize=13, fontweight="bold", color=INK, ha="left")
fig.text(0.04, 0.9, "Scenario B - NOT actual holdings. Crypto share of total wealth is an assumption; sleeve split SOL 50 / DOGE 30 / TRUMP 20.",
         fontsize=8.5, color=INK2, ha="left")
fig.subplots_adjust(left=0.13, right=0.97, top=0.84, bottom=0.12)
fig.savefig(OUT / "chart_B_scenarios.png"); plt.close(fig)

print(metrics.to_string(index=False)); print(); print(sector.to_string(index=False)); print()
print(chk_a[chk_a.breach].to_string(index=False)); print(); print(scen.to_string(index=False))
