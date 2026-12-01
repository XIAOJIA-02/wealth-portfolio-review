"""Target allocations, trade list and risk comparison for portfolio A (notional US$100k).

Three options are compared with today's portfolio on the SAME risk model as risk_metrics.py:
  1 Gradual      - first step toward the limits (partial trims)
  2 IPS-compliant - every draft IPS limit met
  3 Defensive     - IPS-compliant with more cash and a bigger diversified core
Prices needed: data/private/Price_History.csv (not published). Educational case, not investment advice.
"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
NOTIONAL, SELL_FEE = 100_000, 3.14          # notional size; broker's fixed fee per sell (US$)
lim = pd.read_csv(ROOT / "data/ips_limits.csv").set_index("rule").limit_pct.to_dict()
cur = pd.read_csv(ROOT / "data/portfolio_a_weights.csv").set_index("ticker")
sector = cur.sector_assumed.to_dict(); aclass = cur.asset_class.to_dict()
W0 = cur.weight_pct / 100

# ---- target weights (percent of total) ----
T = {
 "1 Gradual":       dict(GOOG=20, SPCX=12, TSLA=9.3, INTC=8.9, ANT=3.4, NVDA=3.0, GFS=1.2, MMF=12.0),
 "2 IPS-compliant": dict(GOOG=10, SPCX=8,  TSLA=8,   INTC=6,   ANT=3.4, NVDA=3.0, GFS=1.2, MMF=10.0),
 "3 Defensive":     dict(GOOG=8,  SPCX=5,  TSLA=5,   INTC=5,   ANT=3.0, NVDA=3.0, GFS=0.0, MMF=15.0),
}
for k, d in T.items():
    d["SPY"] = round(100 - sum(d.values()), 1)          # the diversified core absorbs the rest
targets = pd.DataFrame(T).reindex(W0.index).fillna(0) / 100
targets.insert(0, "0 Current", W0)

# ---- risk model (same as risk_metrics.py) ----
raw = pd.read_csv(ROOT / "data/private/Price_History.csv", header=1)
names = ["GOOG", "SPCX", "TSLA", "INTC", "ANT", "NVDA", "SPY", "GFS"]
px = {}
for i, n in enumerate(names):
    s = pd.DataFrame({"d": pd.to_numeric(raw.iloc[:, i*3], errors="coerce"), "c": pd.to_numeric(raw.iloc[:, i*3+1], errors="coerce")}).dropna()
    s["date"] = pd.to_datetime("1899-12-30") + pd.to_timedelta(np.floor(s.d), unit="D")
    px[n] = s.drop_duplicates("date").set_index("date").c
px = pd.DataFrame(px).sort_index(); px = px[px.index.dayofweek < 5]
core = ["GOOG", "TSLA", "INTC", "NVDA", "SPY", "GFS"]
px = px.drop(px.index[px[core].diff().abs().sum(axis=1) == 0])
ret = np.log(px).diff()
R = ret.loc[px.SPCX.first_valid_index():, names].copy(); R["ANT"] = R["NVDA"]; R = R.dropna()
cov = R.cov() * 252
def _beta(n):
    both = pd.concat([ret[n], ret.SPY], axis=1).dropna()   # same dates only, as in risk_metrics.py
    return both.cov().iloc[0, 1] / both.iloc[:, 1].var()
beta = {n: _beta(n) for n in names if n != "ANT"}
beta["ANT"] = beta["NVDA"]
spy = px.SPY.dropna(); win = spy.loc["2025-02-01":"2025-05-01"]; t1 = win.idxmin(); t0 = spy.loc["2025-02-01":t1].idxmax()
move = {n: px[n].loc[t1] / px[n].loc[t0] - 1 for n in core}; move["ANT"] = move["NVDA"]; move["SPCX"] = beta["SPCX"] * move["SPY"]

def evaluate(w):
    wt = w.reindex(names).fillna(0).values
    vol = np.sqrt(wt @ cov.loc[names, names].values @ wt)
    b = sum(w.get(n, 0) * beta[n] for n in names)
    replay = sum(w.get(n, 0) * move[n] for n in names)
    # IPS breaches (same rules as snapshot_metrics.py)
    br = 0
    br += int(sum((w[t] * 100 > lim["single_name_max_pct"] + 1e-9) for t in w.index if aclass[t] == "equity"))
    sec = pd.Series({t: w[t] for t in w.index if aclass[t] == "equity"}).groupby(pd.Series(sector)).sum() * 100
    br += int((sec > lim["sector_max_pct"] + 1e-9).sum())
    cash = w["MMF"] * 100
    br += int(cash > lim["cash_max_pct"] + 1e-9) + int(cash < lim["cash_min_pct"] - 1e-9)
    return dict(volatility_pct=round(vol * 100, 1), beta_vs_spy=round(b, 2), loss_if_spy_minus20_pct=round(-b * 20, 1),
                loss_in_2025_replay_pct=round(replay * 100, 1), largest_single_stock_pct=round(max(w[t] for t in w.index if aclass[t] == "equity") * 100, 1),
                cash_pct=round(cash, 1), ips_breaches=br)

comp = pd.DataFrame({k: evaluate(targets[k]) for k in targets.columns}).T
comp.index.name = "option"; comp.to_csv(OUT / "recommendation_comparison.csv")

# ---- trade lists (US$ at the 100k notional; whole shares are ignored) ----
trades = []
for k in list(targets.columns)[1:]:
    d = (targets[k] - W0) * NOTIONAL
    for t, v in d.items():
        if abs(v) >= 50:
            trades.append(dict(option=k, ticker=t, action="BUY" if v > 0 else "SELL", amount_usd=int(round(abs(v), -1))))
tr = pd.DataFrame(trades); tr.to_csv(OUT / "recommended_trades.csv", index=False)
cost = tr[(tr.action == "SELL") & (tr.ticker != "MMF")].groupby("option").size().mul(SELL_FEE).round(2).rename("sell_fees_usd")
cost.to_csv(OUT / "recommendation_costs.csv")
targets.mul(100).round(1).to_csv(OUT / "target_weights.csv")

# ---- chart: loss if SPY falls 20% ----
BLUE, INK, INK2, SURF, RED = "#257de0", "#191919", "#666666", "#ffffff", "#c0392b"
d = comp.loss_if_spy_minus20_pct.abs()
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=200); fig.patch.set_facecolor(SURF)
y = np.arange(len(d))[::-1]
ax.barh(y, d.values, 0.5, color=BLUE, edgecolor=SURF, linewidth=2)
for yi, v in zip(y, d.values): ax.text(v + 0.5, yi, f"-{v:.1f}%", va="center", fontsize=9, color=INK)
ax.axvline(20, color=INK2, linestyle=(0, (4, 3)), linewidth=1)
ax.text(20.3, y.max() + 0.55, "IPS tolerance -20%", fontsize=8, color=INK2, va="bottom")
ax.set_yticks(y); ax.set_yticklabels(d.index, fontsize=9.5, color=INK); ax.set_xticks([]); ax.set_xlim(0, d.max() * 1.25)
[s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(axis="y", length=0)
fig.text(0.04, 0.94, "Each step cuts the loss; only Defensive nears the -20% tolerance", fontsize=12.5, fontweight="bold", color=INK)
fig.text(0.04, 0.885, "Portfolio loss if the S&P 500 falls 20% (beta method). ANT proxied by NVDA; SPCX history ~5 months.", fontsize=8.5, color=INK2)
fig.subplots_adjust(left=0.18, right=0.97, top=0.8, bottom=0.04)
fig.savefig(OUT / "chart_recommendations.png"); plt.close(fig)

print(comp.to_string()); print(); print(targets.mul(100).round(1).to_string()); print(); print(tr.to_string(index=False)); print(cost)
