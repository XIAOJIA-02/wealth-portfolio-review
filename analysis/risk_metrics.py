"""Historical risk analysis for portfolio A (needs data/private/Price_History.csv, which is NOT published).

Exported from the Google Sheet 'Price_History' tab (GOOGLEFINANCE daily closes).
Method in plain words:
  1. Read the closes, convert Excel serial dates to real dates, clean obvious data problems.
  2. Daily returns -> volatility, worst drawdown, beta versus SPY for each stock.
  3. Portfolio = TODAY'S weights held constant over the past (a 'what if I had held this mix' test, not the real track record).
  4. Risk contribution: how much of the portfolio's variance each holding is responsible for.
  5. Stress: what the portfolio loses if SPY falls 10/20/30% (beta method) and in a replay of Feb-Apr 2025.
Limits: SPCX has ~5 months of history; ANT has 5 trading days, so ANT is PROXIED by NVDA. Both are flagged in the outputs.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
raw = pd.read_csv(ROOT / "data/private/Price_History.csv", header=1)
w = pd.read_csv(ROOT / "data/portfolio_a_weights.csv").set_index("ticker").weight_pct / 100

# ---- 1. read: eight blocks of (Date, Close, blank) ----
names = ["GOOG", "SPCX", "TSLA", "INTC", "ANT", "NVDA", "SPY", "GFS"]
series = {}
for i, n in enumerate(names):
    d, c = raw.iloc[:, i * 3], raw.iloc[:, i * 3 + 1]
    s = pd.DataFrame({"d": pd.to_numeric(d, errors="coerce"), "c": pd.to_numeric(c, errors="coerce")}).dropna()
    s["date"] = pd.to_datetime("1899-12-30") + pd.to_timedelta(np.floor(s.d), unit="D")  # Excel serial -> date
    series[n] = s.drop_duplicates("date").set_index("date").c
px = pd.DataFrame(series).sort_index()

# ---- data-quality checks (reported, then applied) ----
dq = []
weekend = px.index[px.index.dayofweek >= 5]
dq.append(("Weekend rows (not trading days)", len(weekend)))
px = px.drop(weekend)
core = ["GOOG", "TSLA", "INTC", "NVDA", "SPY", "GFS"]
stale = px.index[(px[core].diff().abs().sum(axis=1) == 0)]
dq.append(("Stale rows (all 6 core prices identical to the day before)", len(stale)))
px = px.drop(stale)
jumps = (px[core].pct_change().abs() > 0.15).sum()
dq.append(("Daily moves >15% in core names (kept, flagged for review)", int(jumps.sum())))
dq.append(("Price history start / end", f"{px.index.min().date()} to {px.index.max().date()}"))
dq.append(("SPCX first price", str(px.SPCX.first_valid_index().date())))
dq.append(("ANT first price / observations", f"{px.ANT.first_valid_index().date()} / {px.ANT.notna().sum()}"))
pd.DataFrame(dq, columns=["check", "result"]).to_csv(OUT / "data_quality_prices.csv", index=False)

# ---- 2. per-asset stats ----
ret = np.log(px).diff()
rows = []
for n in names:
    r = ret[n].dropna()
    p = px[n].dropna()
    dd = (p / p.cummax() - 1).min()
    both = pd.concat([ret[n], ret["SPY"]], axis=1).dropna()
    beta = both.cov().iloc[0, 1] / both.iloc[:, 1].var() if len(both) > 30 else np.nan
    rows.append(dict(ticker=n, observations=len(r), start=p.index.min().date(),
                     ann_vol_pct=round(r.std() * np.sqrt(252) * 100, 1) if len(r) > 30 else np.nan,
                     max_drawdown_pct=round(dd * 100, 1) if len(r) > 30 else np.nan,
                     beta_vs_spy=round(beta, 2) if beta == beta else np.nan,
                     note="insufficient history - proxied by NVDA" if len(r) <= 30 else ("short history (~5 months)" if len(r) < 200 else "")))
stats = pd.DataFrame(rows)
stats.to_csv(OUT / "asset_risk_stats.csv", index=False)

# ---- 3-4. portfolio since SPCX started trading; ANT proxied by NVDA ----
start = px.SPCX.first_valid_index()
R = ret.loc[start:, names].copy()
R["ANT"] = R["NVDA"]                      # PROXY (flagged)
R = R.dropna()
risk = [t for t in names]
wt = w.reindex(risk).fillna(0)            # cash (MMF) = zero volatility, so it only dilutes
port = (R * wt).sum(axis=1)
cov = R.cov() * 252
pvar = float(wt.values @ cov.values @ wt.values)
mrc = cov.values @ wt.values
rc = wt.values * mrc / pvar               # share of total variance
contrib = pd.DataFrame({"ticker": risk, "weight_pct": (wt * 100).round(1).values, "risk_contribution_pct": (rc * 100).round(1)}).sort_values("risk_contribution_pct", ascending=False)
contrib.to_csv(OUT / "risk_contribution_A.csv", index=False)
cum = (1 + port).cumprod()
summary = pd.DataFrame([
    ("Window", f"{R.index.min().date()} to {R.index.max().date()} ({len(R)} trading days)"),
    ("Portfolio annualised volatility %", round(float(np.sqrt(pvar)) * 100, 1)),
    ("Max drawdown of constant-mix portfolio %", round(float((cum / cum.cummax() - 1).min()) * 100, 1)),
    ("1-day 95% historical VaR % (of total)", round(float(-np.percentile(port, 5)) * 100, 2)),
    ("Worst single day %", round(float(port.min()) * 100, 2)),
    ("Top-2 holdings share of risk %", round(float(contrib.risk_contribution_pct.head(2).sum()), 1)),
    ("Caveat", "SPCX ~5 months of history; ANT proxied by NVDA; cash held at 0 return"),
], columns=["metric", "value"])
summary.to_csv(OUT / "portfolio_risk_summary_A.csv", index=False)

# ---- 5. stress tests ----
beta = stats.set_index("ticker").beta_vs_spy
beta["ANT"] = beta["NVDA"]
pbeta = float((wt * beta.reindex(risk)).sum())
st = [(f"SPY -{s}%", round(-pbeta * s, 1)) for s in (10, 20, 30)]
# replay: SPY peak 2025-02-19 -> trough 2025-04-08 (found from the data, not hard-coded dates)
spy = px.SPY.dropna(); win = spy.loc["2025-02-01":"2025-05-01"]
t_end = win.idxmin(); t_start = spy.loc["2025-02-01":t_end].idxmax()
move = {n: px[n].loc[t_end] / px[n].loc[t_start] - 1 for n in core}
move["ANT"] = move["NVDA"]
move["SPCX"] = beta["SPCX"] * move["SPY"]   # SPCX not listed then: beta-scaled estimate
replay = float(sum(wt[n] * move[n] for n in risk) * 100)
st.append((f"Replay {t_start.date()} to {t_end.date()} (SPY {move['SPY']*100:.1f}%), SPCX/ANT estimated", round(replay, 1)))
pd.DataFrame(st, columns=["scenario", "portfolio_loss_pct_of_total"]).to_csv(OUT / "stress_tests_A.csv", index=False)
pd.DataFrame({"portfolio_beta_vs_spy": [round(pbeta, 2)]}).to_csv(OUT / "portfolio_beta_A.csv", index=False)

# ---- chart: weight vs share of risk (two series -> legend) ----
BLUE, ORANGE, INK, INK2, SURF = "#257de0", "#f47230", "#191919", "#666666", "#ffffff"
d = contrib.set_index("ticker").loc[[t for t in contrib.ticker if wt[t] > 0]].iloc[::-1]
y = np.arange(len(d)); h = 0.34
fig, ax = plt.subplots(figsize=(8, 5), dpi=200); fig.patch.set_facecolor(SURF)
ax.barh(y + h / 2, d.weight_pct, h, color=BLUE, edgecolor=SURF, linewidth=2, label="Share of portfolio value (%)")
ax.barh(y - h / 2, d.risk_contribution_pct, h, color=ORANGE, edgecolor=SURF, linewidth=2, label="Share of portfolio risk (%)")
for yi, a, b in zip(y, d.weight_pct, d.risk_contribution_pct):
    ax.text(a + 0.5, yi + h / 2, f"{a:.0f}", va="center", fontsize=8, color=INK)
    ax.text(b + 0.5, yi - h / 2, f"{b:.0f}", va="center", fontsize=8, color=INK)
ax.set_yticks(y); ax.set_yticklabels(d.index, fontsize=9.5, color=INK)
ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.tick_params(axis="y", length=0)
ax.legend(loc="lower right", frameon=False, fontsize=8.5, labelcolor=INK)
top2 = contrib.risk_contribution_pct.head(2).sum()
fig.text(0.04, 0.95, "Risk is more concentrated than value", fontsize=13, fontweight="bold", color=INK)
fig.text(0.04, 0.905, f"Portfolio A - top two risk contributors carry {top2:.0f}% of variance. Window since SPCX listing; ANT proxied by NVDA.", fontsize=8.5, color=INK2)
fig.subplots_adjust(left=0.1, right=0.97, top=0.86, bottom=0.05)
fig.savefig(OUT / "chart_A_risk_vs_weight.png"); plt.close(fig)

for f in ["data_quality_prices", "asset_risk_stats", "risk_contribution_A", "portfolio_risk_summary_A", "stress_tests_A", "portfolio_beta_A"]:
    print("==", f); print(pd.read_csv(OUT / f"{f}.csv").to_string(index=False))
