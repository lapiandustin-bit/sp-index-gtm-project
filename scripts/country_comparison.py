"""
Southeast Asia vs G7 / G20 in 2026: returns, risk, and how much was country-specific (political) risk.
Run from repo root: python scripts/country_comparison.py
Data: data/country_adjclose_2026.csv (Yahoo Finance adjusted closes, USD), data/xisc_jk_2026.csv (IDX, IDR, author upload)

Method
  1. Risk/return: total return, annualized vol, max drawdown, return/vol, historical 95% VaR and CVaR, beta to SPY.
  2. Factor decomposition: r_i,t = a_i + b_i * r_W,t + e_i,t, with r_W = equal-weight average of the 19 G20 country ETFs.
     R^2 = share of daily variance explained by the global factor; 1 - R^2 = country-specific share.
     Return decomposition (log): sum r_i = b_i * sum r_W  +  [T*a_i + sum e_i]  (global part + country-specific part)
  3. Event study: abnormal return AR = r_i - (a_i + b_i r_W) using betas estimated on the 120 trading days before
     each event; cumulative AR over the event window; t = CAR / (sigma_e * sqrt(days)).
"""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

G7 = {"SPY": "United States", "EWC": "Canada", "EWU": "United Kingdom", "EWG": "Germany", "EWQ": "France", "EWI": "Italy", "EWJ": "Japan"}
G20X = {"MCHI": "China", "INDA": "India", "EWZ": "Brazil", "EWW": "Mexico", "EWY": "South Korea", "EWA": "Australia",
        "KSA": "Saudi Arabia", "EZA": "South Africa", "TUR": "Turkey", "ARGT": "Argentina", "EIDO": "Indonesia", "EZU": "Euro area (EU)"}
SEA = {"VNM": "Vietnam", "EWM": "Malaysia", "THD": "Thailand", "EWS": "Singapore", "EPHE": "Philippines"}
NAMES = {**G7, **G20X, **SEA}
GROUP = {**{k: "G7" for k in G7}, **{k: "G20 (non-G7)" for k in G20X}, **{k: "SE Asia (non-G20)" for k in SEA}}
GROUP["EIDO"] = "G20 (non-G7)"   # Indonesia is G20 and SE Asia

px = pd.read_csv("data/country_adjclose_2026.csv", index_col=0, parse_dates=True)
px = px[px["SPY"].notna()]                              # US trading days only (drops FX-only rows)
fx = pd.read_csv("data/country_adjclose_2026.csv", index_col=0, parse_dates=True)["IDR=X"].dropna()
T = list(NAMES)
p = px[T].ffill()
r = np.log(p).diff().dropna()
G20 = list(G7) + list(G20X)
rW = r[G20].mean(axis=1)                                # global factor

rows = []
for t in T:
    x = r[t]; cum = p[t].iloc[-1] / p[t].iloc[0] - 1
    dd = (p[t] / p[t].cummax() - 1).min()
    vol = x.std() * np.sqrt(252)
    var95 = -np.percentile(x, 5); cvar95 = -x[x <= np.percentile(x, 5)].mean()
    b_spy = np.cov(x, r["SPY"])[0, 1] / r["SPY"].var()
    b = np.cov(x, rW)[0, 1] / rW.var(); a = x.mean() - b * rW.mean()
    e = x - a - b * rW; r2 = 1 - e.var() / x.var()
    glob = b * rW.sum(); country = x.sum() - glob
    rows.append(dict(ticker=t, country=NAMES[t], group=GROUP[t], ret_2026=cum, vol=vol, ret_per_vol=cum / vol,
                     max_dd=dd, var95_1d=var95, cvar95_1d=cvar95, beta_spy=b_spy, beta_world=b, r2_world=r2,
                     country_specific_share=1 - r2, logret_global=glob, logret_country=country))
S = pd.DataFrame(rows).sort_values("ret_2026", ascending=False).reset_index(drop=True)
S.to_csv("country_stats_2026.csv", index=False)

# group averages
grp = S.groupby("group")[["ret_2026", "vol", "max_dd", "country_specific_share"]].median()

# Indonesia FX + local market (XISC.JK, IDR)
xi = pd.read_csv("data/xisc_jk_2026.csv", index_col=0, parse_dates=True)
fx0 = fx[fx.index <= xi.index[0]].iloc[-1] if (fx.index <= xi.index[0]).any() else fx.iloc[0]
idr_chg = fx.iloc[-1] / fx.iloc[0] - 1
xisc_local = xi["adj"].iloc[-1] / xi["adj"].iloc[0] - 1
xi_usd = xi["adj"] / fx.reindex(xi.index, method="ffill")
xisc_usd = xi_usd.dropna().iloc[-1] / xi_usd.dropna().iloc[0] - 1
xr = np.log(xi["adj"]).diff().dropna()
traded = xi["vol"] > 0
indo = dict(idr_per_usd_start=round(float(fx.iloc[0]), 0), idr_per_usd_end=round(float(fx.iloc[-1]), 0),
            usd_per_idr_change=round(float(fx.iloc[0] / fx.iloc[-1] - 1), 4),
            xisc_ret_idr=round(float(xisc_local), 4), xisc_ret_usd=round(float(xisc_usd), 4),
            xisc_zero_volume_days=int((~traded).sum()), xisc_days=int(len(xi)),
            xisc_vol_all_days=round(float(xr.std() * np.sqrt(252)), 3),
            xisc_share_days_price_unchanged=round(float((xr == 0).mean()), 3),
            eido_ret_usd=round(float(S.set_index("ticker").loc["EIDO", "ret_2026"]), 4))

# event study
EVENTS = [
    ("Iran war begins (US-Israel strikes Feb 28)", "2026-02-27", 3, ["SPY", "EWJ", "EWG", "EWY", "EIDO", "THD", "VNM", "EWM", "EWS", "EPHE", "EWZ", "KSA", "TUR"]),
    ("Thailand election: Bhumjaithai wins (Feb 8)", "2026-02-06", 1, ["THD"]),
    ("FTSE confirms Vietnam EM upgrade (Apr 7)", "2026-04-07", 1, ["VNM"]),
    ("MSCI proposes Indonesia reclassification (Oct 15)", "2026-10-15", 2, ["EIDO"]),
    ("Brazil: Lula wins runoff (Oct 25)", "2026-10-23", 1, ["EWZ"]),
    ("Malaysia: BN quits Anwar government (Dec 21)", "2026-12-18", 2, ["EWM"]),
]
ev = []
for name, d0, k, tks in EVENTS:
    d0 = pd.Timestamp(d0)
    pos = r.index.searchsorted(d0, side="right")            # first return after d0 close
    win = r.index[pos: pos + k]
    est = r.index[max(0, pos - 120): pos]
    for t in tks:
        xe, we = r.loc[est, t], rW.loc[est]
        b = np.cov(xe, we)[0, 1] / we.var(); a = xe.mean() - b * we.mean()
        se = (xe - a - b * we).std()
        ar = r.loc[win, t] - (a + b * rW.loc[win])
        car = ar.sum(); raw = r.loc[win, t].sum()
        ev.append(dict(event=name, ticker=t, country=NAMES[t], window=f"{win[0].date()} to {win[-1].date()}", days=len(win),
                       raw_return=float(np.expm1(raw)), abnormal_return=float(np.expm1(car)), t_stat=float(car / (se * np.sqrt(len(win))))))
E = pd.DataFrame(ev); E.to_csv("country_event_study_2026.csv", index=False)

# correlations of SE Asia with G7 / G20
corr = r[T].corr()
out = dict(indonesia=indo, group_medians=grp.round(4).to_dict(),
           corr_with_spy={t: round(float(corr.loc[t, "SPY"]), 2) for t in T},
           n_days=int(len(r)), first=str(p.index[0].date()), last=str(p.index[-1].date()))
json.dump(out, open("country_results.json", "w"), indent=1)

# ---------------- charts
COL = {"G7": "#94A3B8", "G20 (non-G7)": "#334155", "SE Asia (non-G20)": "#B91C1C"}
def clean(ax):
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
# 1 risk-return
fig, ax = plt.subplots(figsize=(8.5, 5), dpi=160)
for g, c in COL.items():
    d = S[S.group == g]; ax.scatter(d.vol * 100, d.ret_2026 * 100, s=40, color=c, label=g, zorder=3)
OFF = {"Canada": (-30, -9), "Saudi Arabia": (-12, -10), "India": (3, 4), "Australia": (-38, 3), "Italy": (-4, 5), "France": (3, -9), "Euro area (EU)": (4, 4), "Germany": (4, -2)}
for _, rw in S.iterrows():
    ax.annotate(rw.country, (rw.vol * 100, rw.ret_2026 * 100), fontsize=6.5, xytext=OFF.get(rw.country, (3, 2)), textcoords="offset points")
ax.scatter([S.set_index("ticker").loc["EIDO", "vol"] * 100], [S.set_index("ticker").loc["EIDO", "ret_2026"] * 100], s=140, facecolors="none", edgecolors="#B91C1C", lw=1.5, zorder=4)
ax.axhline(0, color="#111", lw=.6)
ax.set_xlabel("Annualized volatility, 2026 (%)"); ax.set_ylabel("Total return in USD, 2026 (%)")
ax.set_title("2026 country ETFs: return vs. risk (Indonesia circled)", loc="left", fontsize=10, fontweight="bold")
ax.legend(fontsize=7, frameon=False, loc="lower right"); clean(ax)
plt.tight_layout(); plt.savefig("charts/country_risk_return.png"); plt.close()
# 2 decomposition
D = S.sort_values("logret_country")
fig, ax = plt.subplots(figsize=(8.5, 6.2), dpi=160)
y = np.arange(len(D))
ax.barh(y, D.logret_global * 100, color="#94A3B8", label="Global market part (beta x world)")
ax.barh(y, D.logret_country * 100, left=np.where((D.logret_country > 0) == (D.logret_global > 0), D.logret_global * 100, 0), color="#B91C1C", alpha=.85, label="Country-specific part (politics, policy, FX, sectors)")
ax.set_yticks(y); ax.set_yticklabels([f"{c} ({g.split()[0]})" for c, g in zip(D.country, D.group)], fontsize=7)
ax.axvline(0, color="#111", lw=.6); ax.set_xlabel("Contribution to 2026 log return (percentage points)")
ax.set_title("Where 2026 returns came from: global factor vs. country-specific", loc="left", fontsize=10, fontweight="bold")
ax.legend(fontsize=7, frameon=False, loc="lower right"); clean(ax)
plt.tight_layout(); plt.savefig("charts/country_decomposition.png"); plt.close()
# 3 drawdown paths SE Asia vs G7 median
fig, ax = plt.subplots(figsize=(8.5, 4), dpi=160)
norm = p / p.iloc[0] * 100
ax.plot(norm.index, norm[list(G7)].median(axis=1), color="#94A3B8", lw=2, label="G7 median")
ax.plot(norm.index, norm[[t for t in G20X if t != "EIDO"]].median(axis=1), color="#334155", lw=2, label="G20 non-G7 median (ex-Indonesia)")
for t, c in [("EIDO", "#B91C1C"), ("VNM", "#F59E0B"), ("THD", "#10B981"), ("EWM", "#6366F1")]:
    ax.plot(norm.index, norm[t], color=c, lw=1.2, label=NAMES[t])
for d, lab in [("2026-02-28", "Iran war"), ("2026-10-15", "MSCI Indonesia"), ("2026-10-26", "Brazil vote"), ("2026-12-21", "Malaysia BN exit")]:
    ax.axvline(pd.Timestamp(d), color="#111", lw=.5, ls=":"); ax.text(pd.Timestamp(d), 152, lab, fontsize=6, rotation=90, va="top")
ax.set_ylabel("Growth of $100 (USD)"); ax.set_ylim(45, 155)
ax.set_title("2026 path: Southeast Asia vs. G7 and G20 medians", loc="left", fontsize=10, fontweight="bold")
ax.legend(fontsize=6.5, frameon=False, ncol=2, loc="lower left"); clean(ax)
plt.tight_layout(); plt.savefig("charts/country_paths.png"); plt.close()

pd.set_option("display.width", 250)
print(S[["country", "group", "ret_2026", "vol", "ret_per_vol", "max_dd", "beta_spy", "r2_world", "logret_global", "logret_country"]].round(3).to_string(index=False))
print(grp.round(3)); print(json.dumps(indo, indent=1)); print(E.round(3).to_string(index=False))
