"""
One-year outcome probabilities for a hypothetical $10,000 in each option, from real 2026 daily returns.
Educational scenario analysis, not investment advice. Run from repo root.

Method: stationary block bootstrap (mean block 10 days) of the joint daily return matrix, so cross-country
correlation and volatility clustering are kept. 20,000 one-year paths (252 days) per scenario.
Scenarios
  A Neutral      : each fund's 2026 average daily return removed (zero drift) -> pure risk, no forecast
  B 2026 repeats : raw 2026 returns resampled (drift included)
  C Global shock : neutral + world-factor drawdown of -15% over the year, passed through each fund's beta
  D Local shock  : neutral + one-off country political jump; probability 2/24 per country-year
                   (2026: Brazil and Indonesia had |t| > 5 shocks), size drawn from the observed -16% / -19%
Options: single countries, an equal-weight ASEAN basket (EIDO, THD, EWM, EWS, EPHE, VNM), EEM, SPY, equal-weight G7.
"""
import json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

px = pd.read_csv("data/country_adjclose_2026.csv", index_col=0, parse_dates=True)
px = px[px["SPY"].notna()]
fund_px = pd.read_csv("data/fund_adjclose_2026.csv", index_col=0, parse_dates=True)
px["EEM"] = fund_px["EEM"].reindex(px.index)
G7 = ["SPY", "EWC", "EWU", "EWG", "EWQ", "EWI", "EWJ"]
G20 = G7 + ["MCHI", "INDA", "EWZ", "EWW", "EWY", "EWA", "KSA", "EZA", "TUR", "ARGT", "EIDO", "EZU"]
ASEAN = ["EIDO", "THD", "EWM", "EWS", "EPHE", "VNM"]
cols = sorted(set(G20 + ASEAN + ["EEM"]))
R = np.log(px[cols].ffill()).diff().dropna()
rW = R[G20].mean(axis=1)
beta = {c: np.cov(R[c], rW)[0, 1] / rW.var() for c in cols}
X = np.expm1(R.values)                      # simple daily returns
mu = X.mean(0)
idx = {c: i for i, c in enumerate(cols)}

OPTIONS = {"Indonesia (EIDO)": ["EIDO"], "Vietnam (VNM)": ["VNM"], "Thailand (THD)": ["THD"], "Malaysia (EWM)": ["EWM"],
           "ASEAN basket (6 funds)": ASEAN, "Emerging markets (EEM)": ["EEM"], "US (SPY)": ["SPY"], "G7 basket (7 funds)": G7}
N, H, B = 20_000, 252, 10
rng = np.random.default_rng(2027)

def bootstrap_idx(n):
    out = np.empty((n, H), dtype=int); T = len(X)
    start = rng.integers(0, T, n); out[:, 0] = start
    for t in range(1, H):
        new = rng.random(n) < 1 / B
        out[:, t] = np.where(new, rng.integers(0, T, n), (out[:, t - 1] + 1) % T)
    return out

I = bootstrap_idx(N)                        # same paths for every scenario/option (common random numbers)
betas = np.array([beta[c] for c in cols])
JUMP_P, JUMPS = 2 / 24, np.array([-0.161, -0.190])
jump_draw = (rng.random((N, len(cols))) < JUMP_P) * rng.choice(JUMPS, (N, len(cols)))
jump_day = rng.integers(0, H, (N, len(cols)))

def run(scenario):
    D = X[I]                                # (N, H, assets)
    if scenario != "B": D = D - mu          # neutral drift
    if scenario == "C": D = D + betas * (np.log(0.85) / H)
    res = {}
    for name, tk in OPTIONS.items():
        j = [idx[t] for t in tk]
        d = D[:, :, j].mean(2)              # equal-weight, daily rebalanced
        if scenario == "D":
            jd = np.zeros((N, H))
            for k in j:
                jd[np.arange(N), jump_day[:, k]] += jump_draw[:, k] / len(j)
            d = d + jd
        wealth = 10_000 * np.cumprod(1 + d, axis=1)
        end = wealth[:, -1]; ret = end / 10_000 - 1
        mdd = (wealth / np.maximum.accumulate(wealth, axis=1) - 1).min(1)
        res[name] = dict(median_end=float(np.median(end)), p5_end=float(np.percentile(end, 5)), p95_end=float(np.percentile(end, 95)),
                         p_loss=float((ret < 0).mean()), p_loss_10=float((ret < -0.10).mean()), p_loss_25=float((ret < -0.25).mean()),
                         p_gain_10=float((ret > 0.10).mean()), median_max_dd=float(np.median(mdd)), p_dd_worse_30=float((mdd < -0.30).mean()), ret=ret)
    spy = res["US (SPY)"]["ret"]
    for name in res: res[name]["p_beat_spy"] = float((res[name]["ret"] > spy).mean())
    return res

SC = {"A": "Neutral (risk only, no forecast)", "B": "2026 conditions repeat", "C": "Global shock (world -15%)", "D": "Local political shock risk"}
allres = {k: run(k) for k in SC}
out = {SC[k]: {n: {m: (round(v, 3) if isinstance(v, float) and m.startswith("p") else round(v)) for m, v in d.items() if m != "ret"} for n, d in r.items()} for k, r in allres.items()}
json.dump(out, open("scenario_results.json", "w"), indent=1)
rows = []
for k, r in allres.items():
    for n, d in r.items():
        rows.append(dict(scenario=SC[k], option=n, median_end=round(d["median_end"]), p5_end=round(d["p5_end"]), p95_end=round(d["p95_end"]),
                         p_loss=d["p_loss"], p_loss_over_10pct=d["p_loss_10"], p_loss_over_25pct=d["p_loss_25"], p_gain_over_10pct=d["p_gain_10"],
                         median_max_drawdown=d["median_max_dd"], p_drawdown_worse_30pct=d["p_dd_worse_30"], p_beat_spy=d["p_beat_spy"]))
T = pd.DataFrame(rows); T.to_csv("scenario_probabilities.csv", index=False)

# chart: P(loss > 10%) by option and scenario
fig, ax = plt.subplots(figsize=(8.5, 4.4), dpi=160)
names = list(OPTIONS); x = np.arange(len(names)); w = 0.2
cols_c = ["#94A3B8", "#334155", "#F59E0B", "#B91C1C"]
for i, k in enumerate(SC):
    ax.bar(x + (i - 1.5) * w, [allres[k][n]["p_loss_10"] * 100 for n in names], w, color=cols_c[i], label=SC[k])
ax.set_xticks(x); ax.set_xticklabels([n.replace(" (", "\n(") for n in names], fontsize=7)
ax.set_ylabel("Probability of losing more than 10% in 1 year (%)")
ax.set_title("Hypothetical $10,000 for one year: chance of a >10% loss (20,000 simulations each)", loc="left", fontsize=9.5, fontweight="bold")
ax.legend(fontsize=7, frameon=False); [ax.spines[s].set_visible(False) for s in ["top", "right"]]
plt.tight_layout(); plt.savefig("charts/scenario_loss_probability.png"); plt.close()
pd.set_option("display.width", 250)
print(T.drop(columns=["p95_end"]).to_string(index=False))
