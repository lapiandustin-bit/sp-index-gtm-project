"""
Quant model v2 - S&P Indonesia/ASEAN index go-to-market.
Run from repo root:  python scripts/quant_model.py

REAL INPUTS (sources in data_sources.md)
  - Fund AUM, expense ratio, index provider: prospect_list.csv (stockanalysis.com, 2026-12-31)
  - Daily adjusted prices 2026 for all 18 prospects + SPY: data/fund_adjclose_2026.csv
  - Index-switch base rate: ~280 US ETF index switches (Nasdaq, data to 9/30/2025)
    over ~37,700 fund-years (ICI ETF counts, interpolated)
  - S&P DJI blended asset-linked fee: $1,206M / $4.772T avg ETF AUM = 2.53 bps (FY2025 10-K, upper bound)
  - Switch economics: refile cost > $100K, 1-3 bps savings (Nasdaq)
ASSUMPTIONS (labeled A#) are planning inputs with sensitivity tests.

MODEL
  Win time    tau_i ~ Exponential(lambda_i(h_i))          (Poisson hazard)
  Hazard      lambda_i(h) = lambda0 * g_i * m_i(h)
              lambda0 ~ Gamma(280, 37,730 fund-yrs)       (Bayesian posterior, real)
              g_i = min(1, AUM_i * Delta / C)              (switch-cost feasibility, real anchors)
              m_i(h) = 1 + M_k (1 - exp(-h/kappa_k))       (sales-effort lift, A1-A2)
  Win prob    P_i(h) = 1 - exp(-lambda_i(h) * T)
  Fee         F_i,t = min(f, c * ER_i) * AUM_i,t,  f ~ Tri(1.0, 2.0, 2.53) bps   (A3 cap c)
  AUM         multivariate GBM, covariance Sigma estimated from 2026 daily log returns
  Value       PV of F from (tau_i + L_i) to T, L ~ LogNormal(ln 0.5yr, 0.5) (A4), r = 8% (A5)
  Optimizer   max_h  sum_i V_i P_i(h_i) - theta * log P(no win)   s.t. sum h_i = H, h_i >= 0
              log P(no win) = -sum_i lambda_i(h_i) T  -> separable, concave -> KKT water-filling
"""
import json
import numpy as np, pandas as pd
from scipy import stats, optimize
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = {}
# ------------------------------------------------------------------ real data
df = pd.read_csv("prospect_list.csv")
df = df[df["Index provider"].isin(["MSCI", "FTSE Russell", "MarketVector"])].reset_index(drop=True)
SEA = {"EIDO", "IDX", "ASEA", "EWM", "THD", "EPHE", "VNM", "EWS"}
df["track"] = np.where(df.Ticker.isin(SEA), "B", "A")
aum0 = df["AUM ($M)"].values * 1e6
er = df["Expense ratio (%)"].values / 100
px = pd.read_csv("data/fund_adjclose_2026.csv", index_col=0, parse_dates=True)
lr = np.log(px).diff().dropna()
tick = df.Ticker.tolist()
Sigma = lr[tick].cov().values * 252                    # annualized covariance (real)
vol = np.sqrt(np.diag(Sigma))
beta_spy = (lr[tick].apply(lambda c: np.cov(c, lr["SPY"])[0, 1]) / lr["SPY"].var()).values
out["risk"] = {t: dict(vol=round(float(v), 3), beta_spy=round(float(b), 2), ret_2026=round(float(px[t].iloc[-1]/px[t].iloc[0]-1), 3))
               for t, v, b in zip(tick, vol, beta_spy)}

# market structure stats (all 20 funds)
full = pd.read_csv("prospect_list.csv")
sp = full.groupby("Index provider")["AUM ($M)"].sum(); si = full.groupby("Issuer")["AUM ($M)"].sum()
out["hhi_provider"] = round(float(((sp / sp.sum())**2).sum() * 1e4))
out["hhi_issuer"] = round(float(((si / si.sum())**2).sum() * 1e4))
reg = stats.linregress(np.log10(full["AUM ($M)"]), full["Expense ratio (%)"] * 100)
out["ols_er_bps_per_10x_aum"] = dict(slope=round(reg.slope, 1), r2=round(reg.rvalue**2, 2), p=round(reg.pvalue, 3))

# real anchors
SWITCHES, FUND_YEARS = 280, 37_730
LAM_A, LAM_B = SWITCHES, FUND_YEARS                    # Gamma posterior (flat prior)
SP_SHARE = 1/3                                         # S&P DJI: ~1/3 of ETF assets track its indices (S&P brochure); A0: switches split in proportion
lam0 = LAM_A / LAM_B * SP_SHARE
F_HI = 1206 / 4_772_000                                # 2.53 bps, S&P FY2025 10-K, upper bound
DELTA, COST = 0.0002, 100_000                          # Nasdaq: 1-3 bps savings, >$100K refile
g = np.minimum(1.0, aum0 * DELTA / COST)
out["anchors"] = dict(lambda0=round(lam0, 5), lambda0_ci90=[round(x * SP_SHARE, 5) for x in stats.gamma.ppf([.05, .95], LAM_A, scale=1/LAM_B)], any_switch_rate=round(LAM_A/LAM_B, 5),
                      p_switch_3yr_base=round(1-np.exp(-3*lam0), 4), sp_fee_bps_upper=round(F_HI*1e4, 2))

# ------------------------------------------------------------------ assumptions
T, H, R = 3.0, 160, 0.08                               # horizon yrs, sales hours, discount (A5)
M = np.where(df.track == "B", 6.0, 3.0)                # A1: max hazard lift from full effort
KAP = np.where(df.track == "B", 15.0, 40.0)            # A2: hours to reach 63% of lift
CAP = 1/3                                              # A3: license fee <= 1/3 of fund fee
L_MED, L_SIG = 0.5, 0.5                                # A4: close lag (yrs) after decision
F_MODE = 0.0002
fee_rate = np.minimum(F_MODE, CAP * er)                # expected-case fee rate per fund

def annuity(a, b, r=R):                                # PV of $1/yr paid continuously from a to b
    a = np.clip(a, 0, T); b = np.clip(b, 0, T)
    return np.where(b > a, (np.exp(-r*a) - np.exp(-r*b)) / r, 0.0)

# value if won (first-order: decision at mid-horizon of remaining window)
V = fee_rate * aum0 * annuity(T/2 + L_MED, T)
def lam(h): return lam0 * g * (1 + M * (1 - np.exp(-h / KAP)))
def P(h): return 1 - np.exp(-lam(h) * T)
def dlam(h): return lam0 * g * M / KAP * np.exp(-h / KAP)

# ------------------------------------------------------------------ KKT optimizer
def kkt(theta, budget=H):
    """max sum V_i P_i(h_i) + theta * sum lambda_i(h_i) T  (= -theta log P0), sum h = budget.
    Marginal value  mv_i(h) = dlam_i(h) T [ V_i exp(-lam_i(h) T) + theta ]  is decreasing in h.
    Water-filling: find mu with sum_i h_i(mu) = budget, h_i(mu) solves mv_i(h_i) = mu."""
    def mv(h, i): return dlam(h)[i] * T * (V[i] * np.exp(-lam(h)[i] * T) + theta)
    def h_of(mu):
        hs = np.zeros(len(V))
        for i in range(len(V)):
            e = np.zeros(len(V))
            f = lambda x: (e.__setitem__(i, x), mv(e, i))[1] - mu
            if f(0) <= 0: continue
            hi = 1.0
            while f(hi) > 0: hi *= 2
            hs[i] = optimize.brentq(f, 0, hi)
        return hs
    lo, hi = 1e-12, max(mv(np.zeros(len(V)), i) for i in range(len(V)))
    mu = optimize.brentq(lambda m: h_of(m).sum() - budget, lo, hi, xtol=1e-10)
    return h_of(mu), mu

def p0(h): return float(np.exp(-(lam(h) * T).sum()))
def ev(h): return float((V * P(h)).sum())

# frontier over theta
thetas = [0] + list(np.geomspace(1e4, 1e9, 40))
front = []
for th in thetas:
    h, mu = kkt(th); front.append(dict(theta=th, ev=ev(h), p0=p0(h), h=h))
out["analytic_max_ev"] = dict(ev=round(front[0]["ev"]), p0=round(front[0]["p0"], 3))
out["analytic_min_p0"] = round(min(f["p0"] for f in front), 3)

# ------------------------------------------------------------------ Monte Carlo
N = 100_000
def simulate(h, n=N, seed=11, o=None):
    o = o or {}
    rng = np.random.default_rng(seed)
    J = len(V)
    lam0_s = rng.gamma(LAM_A, 1/LAM_B, n)[:, None] * SP_SHARE * o.get("lam_mult", 1.0)
    f_s = rng.triangular(o.get("f_lo", 0.0001), o.get("f_md", F_MODE), o.get("f_hi", F_HI), n)[:, None]
    qa = 2 * rng.beta(4, 4, n)[:, None]; qb = 2 * rng.beta(4, 4, n)[:, None]  # pitch quality per track
    Mm = np.where(df.track.values == "B", o.get("MB", 6.0), o.get("MA", 3.0))[None, :]
    q = np.where(df.track.values == "B", qb, qa)
    lam_s = lam0_s * g[None, :] * (1 + Mm * q * (1 - np.exp(-h[None, :] / KAP[None, :])))
    tau = rng.exponential(1 / lam_s)
    Lg = np.exp(np.log(o.get("L_med", L_MED)) + L_SIG * rng.standard_normal((n, J)))
    start = tau + Lg
    won = start < T
    # AUM: correlated GBM, zero expected return, yearly steps, real covariance
    S = Sigma * o.get("vol_mult", 1.0)**2
    C = np.linalg.cholesky(S + 1e-12 * np.eye(J))
    pv = np.zeros((n, J)); aum = np.repeat(aum0[None, :], n, 0)
    rate = np.minimum(f_s, CAP * er[None, :])
    for y in range(3):
        a, b = y, y + 1
        pv += won * rate * aum * annuity(np.maximum(start, a), np.full_like(start, b))
        z = rng.standard_normal((n, J)) @ C.T
        aum = aum * np.exp(z - 0.5 * np.diag(S)[None, :])
    yr1 = won * rate * aum0[None, :] * np.clip(1 - start, 0, None)
    return pv.sum(1), yr1.sum(1), won

def summarize(pv, yr1, won):
    return dict(mean_pv=float(pv.mean()), p50=float(np.median(pv)), p90=float(np.percentile(pv, 90)),
                p95=float(np.percentile(pv, 95)), p_zero=float((~won.any(1)).mean()),
                mean_yr1=float(yr1.mean()), sd_pv=float(pv.std()),
                exp_wins=float(won.sum(1).mean()))

# risk-constrained choice: smallest theta with simulated P(no win) <= target
TARGET_P0 = None   # set after seeing feasible range (see below)
base_h = front[0]["h"]
mc_front = []
for f in front[::4] + [front[-1]]:
    s = summarize(*simulate(f["h"], 30_000)); s["theta"] = f["theta"]; mc_front.append(s)
p0s = [m["p_zero"] for m in mc_front]
out["mc_p0_range"] = [round(min(p0s), 3), round(max(p0s), 3)]

# Risk rule (A6): accept a plan only if it gives up <= 25% of max expected value; among those,
# pick the one with the lowest probability of no win.  (Equivalent to a mean-risk efficient point.)
max_ev = max(m["mean_pv"] for m in mc_front)
ok = [m for m in mc_front if m["mean_pv"] >= 0.75 * max_ev]
best = min(ok, key=lambda m: m["p_zero"])
THETA_STAR = best["theta"]
h_star, mu_star = kkt(THETA_STAR)
out["theta_star"] = THETA_STAR

H_EQ = np.full(len(V), H / len(V))
idx_big = np.argsort(-aum0)[:4]; H_BIG = np.zeros(len(V)); H_BIG[idx_big] = H / 4
isB = df.track.values == "B"; H_B = np.where(isB, H / isB.sum(), 0.0)
plans = {"Max expected value (theta=0)": base_h, "Risk-adjusted optimum (recommended)": h_star,
         "Equal split": H_EQ, "Biggest 4 funds only": H_BIG, "Indonesia/SE Asia only": H_B, "No sales effort": np.zeros(len(V))}
res = {}
for k, h in plans.items():
    pv, yr1, won = simulate(h)
    res[k] = summarize(pv, yr1, won)
    if k.startswith("Risk-adjusted"): pv_star = pv
out["strategies"] = {k: {a: (round(b, 4) if a in ("p_zero", "exp_wins") else round(b)) for a, b in v.items()} for k, v in res.items()}
lift = res["Risk-adjusted optimum (recommended)"]["mean_pv"] - res["No sales effort"]["mean_pv"]
out["value_of_sales_effort"] = dict(total=round(lift), per_hour=round(lift / H))

# ------------------------------------------------------------------ sensitivity (common random numbers)
base_mean = summarize(*simulate(h_star, 40_000))["mean_pv"]
tests = {
    "Switch base rate x0.5 / x1.5": ({"lam_mult": .5}, {"lam_mult": 1.5}),
    "Sales lift M: A 1.5,B 3 / A 6,B 12": ({"MA": 1.5, "MB": 3}, {"MA": 6, "MB": 12}),
    "Fee mode 1.5 / 2.4 bps": ({"f_md": .00015}, {"f_md": .00024}),
    "Close lag 1.0 / 0.25 yr": ({"L_med": 1.0}, {"L_med": .25}),
    "AUM vol x1.5 / x0.5": ({"vol_mult": 1.5}, {"vol_mult": .5}),
}
tor = {k: [summarize(*simulate(h_star, 40_000, o=lo))["mean_pv"], summarize(*simulate(h_star, 40_000, o=hi))["mean_pv"]] for k, (lo, hi) in tests.items()}
out["tornado_base"] = round(base_mean); out["tornado"] = {k: [round(a), round(b)] for k, (a, b) in tor.items()}

# ------------------------------------------------------------------ Bayesian: update switch hazard with own pipeline
# Each prospect-year with no win is exposure; a win is an event. Gamma-Poisson conjugacy.
bay = []
for yrs_exp, wins in [(0, 0), (4, 0), (4, 1), (8, 1)]:
    pass
out["bayes_note"] = "280 historical switches dominate; own pipeline data barely moves the base rate. Learning happens in the lift M (see quant_analysis.md)."
# Beta update for Track B demo-to-win conversion, prior matched to model (method of moments)
pB = 1 - np.exp(-lam(h_star)[isB] * T); m_ = float(pB.mean()); v_ = max(float(pB.var()), 1e-5)
k_ = m_ * (1 - m_) / v_ - 1; a0, b0 = max(m_ * k_, .5), max((1 - m_) * k_, .5)
out["trackB_prior_beta"] = [round(a0, 2), round(b0, 2)]
out["trackB_demo_update"] = []
for d_, w_ in [(0, 0), (5, 0), (5, 1), (10, 1), (10, 2)]:
    a_, b_ = a0 + w_, b0 + d_ - w_
    out["trackB_demo_update"].append(dict(prospects=d_, wins=w_, mean=round(a_/(a_+b_), 3), ci90=[round(x, 3) for x in stats.beta.ppf([.05, .95], a_, b_)]))

# ------------------------------------------------------------------ outputs
tbl = df[["Ticker", "Issuer", "track", "AUM ($M)", "Expense ratio (%)"]].copy()
tbl["vol_2026"] = vol.round(3); tbl["beta_spy"] = beta_spy.round(2); tbl["cost_feasibility_g"] = g.round(2)
tbl["fee_bps"] = (fee_rate * 1e4).round(2); tbl["value_if_won_$"] = V.round(0)
tbl["p_base_3yr"] = P(np.zeros(len(V))).round(4)
tbl["hours_max_ev"] = base_h.round(1); tbl["hours_recommended"] = h_star.round(1)
tbl["p_win_recommended"] = P(h_star).round(4); tbl["ev_recommended_$"] = (V * P(h_star)).round(0)
tbl = tbl.sort_values("hours_recommended", ascending=False)
tbl.to_csv("quant_strategy_table.csv", index=False)
out["analytic_frontier"] = [dict(theta=float(f["theta"]), ev=round(f["ev"]), p0=round(f["p0"], 4)) for f in front]
json.dump(out, open("quant_results.json", "w"), indent=1)

RED, GREY, DK = "#B91C1C", "#94A3B8", "#111827"
def clean(ax):
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
# 1 frontier (analytic + MC points)
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=160)
ax.plot([f["p0"] for f in front], [f["ev"]/1e6 for f in front], "-", color=GREY, label="Analytic frontier (KKT, independent deals)")
ax.plot([m["p_zero"] for m in mc_front], [m["mean_pv"]/1e6 for m in mc_front], "o", color=DK, ms=4, label="Monte Carlo (correlated, 30k paths)")
rs = res["Risk-adjusted optimum (recommended)"]; rm = res["Max expected value (theta=0)"]
ax.plot(rs["p_zero"], rs["mean_pv"]/1e6, "o", color=RED, ms=10, label="Recommended")
ax.annotate("max EV", (rm["p_zero"], rm["mean_pv"]/1e6), xytext=(4, -14), textcoords="offset points", fontsize=8)
ax.set_xlabel("P(plan wins no client in 3 years)"); ax.set_ylabel("Expected 3-yr PV of license fees ($M)")
ax.set_title("Risk-return frontier: theta trades expected value for probability of winning something", loc="left", fontsize=10, fontweight="bold")
ax.legend(fontsize=7, frameon=False); clean(ax); plt.tight_layout(); plt.savefig("charts/frontier.png"); plt.close()
# 2 strategies
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=160)
names = list(res)[::-1]; mean = np.array([res[k]["mean_pv"] for k in names])/1e6
p90 = np.array([res[k]["p90"] for k in names])/1e6; p50 = np.array([res[k]["p50"] for k in names])/1e6
ax.barh(names, mean, color=[RED if "recommended" in k else GREY for k in names])
for i, k in enumerate(names):
    ax.text(mean[i] + .02, i, f"${mean[i]:.2f}M   P(no win) {res[k]['p_zero']:.0%}", va="center", fontsize=7.5)
ax.set_xlabel("Expected 3-yr PV ($M), 100,000 simulations"); ax.set_xlim(0, mean.max() * 1.9)
ax.set_title("Same 160 sales hours, six plans", loc="left", fontsize=10, fontweight="bold"); clean(ax)
plt.tight_layout(); plt.savefig("charts/strategy_comparison.png"); plt.close()
# 3 tornado
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=160)
it = sorted(tor.items(), key=lambda kv: abs(kv[1][1] - kv[1][0]))
for i, (k, (lo, hi)) in enumerate(it):
    ax.barh(i, (lo - base_mean)/1e6, color=GREY); ax.barh(i, (hi - base_mean)/1e6, color=RED)
ax.set_yticks(range(len(it))); ax.set_yticklabels([k for k, _ in it], fontsize=8); ax.axvline(0, color=DK, lw=.8)
ax.set_xlabel(f"Change in expected PV vs base \\${base_mean/1e6:.2f}M, in millions of dollars")
ax.set_title("Sensitivity of the recommended plan (grey = low case, red = high case)", loc="left", fontsize=10, fontweight="bold"); clean(ax)
plt.tight_layout(); plt.savefig("charts/tornado.png"); plt.close()
# 4 distribution
fig, ax = plt.subplots(figsize=(8, 3.8), dpi=160)
v = pv_star / 1e6; ax.hist(v[v > 0], bins=80, color=RED, alpha=.85)
ax.set_title(f"Recommended plan: distribution of 3-yr PV (P(no win) = {(pv_star == 0).mean():.0%}, wins shown)", loc="left", fontsize=10, fontweight="bold")
ax.set_xlabel("PV of license fees ($M)"); ax.set_ylabel("Simulations"); clean(ax)
plt.tight_layout(); plt.savefig("charts/mc_distribution.png"); plt.close()
# 5 real risk
fig, ax = plt.subplots(figsize=(8, 4), dpi=160)
ax.scatter(beta_spy, vol, s=np.sqrt(aum0/1e6)*2, c=[RED if t == "B" else GREY for t in df.track], alpha=.8)
for t, b, s in zip(tick, beta_spy, vol): ax.annotate(t, (b, s), fontsize=7, xytext=(3, 3), textcoords="offset points")
ax.set_xlabel("Beta to SPY (2026 daily)"); ax.set_ylabel("Annualized volatility (2026)")
ax.set_title("Real 2026 risk of prospect funds (red = Indonesia/SE Asia, size = AUM)", loc="left", fontsize=10, fontweight="bold"); clean(ax)
plt.tight_layout(); plt.savefig("charts/real_risk.png"); plt.close()

print(json.dumps({k: out[k] for k in ["anchors", "strategies", "value_of_sales_effort", "theta_star", "mc_p0_range", "tornado_base", "tornado", "hhi_provider", "ols_er_bps_per_10x_aum", "trackB_prior_beta"]}, indent=1))
print(tbl.to_string(index=False))
