# Quant Model: Allocating Sales Effort for an S&P Indonesia / ASEAN Index

*Code: `scripts/quant_model.py` (seeded, reproducible). Outputs: `quant_results.json`, `quant_strategy_table.csv`, `charts/`. Data sources: `data_sources.md`.*
*Student project, not affiliated with S&P Dow Jones Indices.*

---

## 1. Problem
An index sales team has **H = 160 hours** over 8 weeks and 18 prospect ETFs that track competitor indexes (MSCI, FTSE Russell, MarketVector). How should the hours be split to maximize the value of licensing wins over **T = 3 years**, while managing the risk that the plan wins nothing?

## 2. Real data used
| Input | Value | Source |
|---|---|---|
| AUM, expense ratio, index provider (18 funds) | see `prospect_list.csv` | stockanalysis.com, checked 2026-12-31 |
| Daily adjusted prices, 2026, 18 funds + SPY | 250 trading days | Yahoo Finance chart API; SPY file supplied by the author |
| U.S. ETF index switches, all history | ≈ 280 | Nasdaq Index Product Intelligence (data to 9/30/2025) |
| U.S. ETF fund-years, 1993 to 9/2025 | ≈ 37,730 | ICI Fact Book ETF counts, interpolated |
| S&P DJI blended asset-linked fee | ≤ 2.53 bps | S&P Global FY2025 10-K: $1,206M fees ÷ $4.772T average ETF AUM |
| Switch economics | refiling > $100K; savings of 1–3 bps | Nasdaq |
| S&P DJI share of ETF assets | ≈ 1/3 | S&P DJI capabilities brochure |

## 3. Model

### 3.1 Win process (Poisson hazard)
Fund *i* adopts the S&P index at a random time τᵢ ~ Exponential(λᵢ). The hazard is

$$\lambda_i(h_i) = \underbrace{\lambda_0 \, s}_{\text{base rate}} \cdot \underbrace{g_i}_{\text{cost feasibility}} \cdot \underbrace{\big(1 + M_k(1 - e^{-h_i/\kappa_k})\big)}_{\text{sales lift}}$$

- **Base rate (real).** λ₀ is the historical rate at which ETFs switch index: 280 switches over 37,730 fund-years gives **0.742% per year**. The Bayesian posterior is Gamma(280, 37,730), with a 90% interval of 0.67%–0.82%. The factor s = 1/3 assumes switches go to providers in proportion to their asset share. That gives **0.247% per year toward S&P**, or **0.74% over 3 years**.
- **Cost feasibility (real anchors).** gᵢ = min(1, AUMᵢ·Δ / C), with Δ = 2 bps (midpoint of Nasdaq's 1–3 bps) and C = $100K. A fund that can't earn back its refiling cost is less likely to switch: g = 0.06 for IDX ($29M) and 1.0 for funds above $500M.
- **Sales lift (assumption).** Mₖ is the maximum multiplier on the hazard from full sales effort, and κₖ is the effort scale in hours. For big EM/Asia funds (Track A), M = 3 and κ = 40 h. For Indonesia/SE Asia funds (Track B), M = 6 and κ = 15 h, because the product fits them better. These are the least certain inputs; section 6 tests them.

The 3-year win probability is **Pᵢ(h) = 1 − e^{−λᵢ(h)T}**.

### 3.2 Value of a win
- **Fee rate:** fᵢ = min(f, c·ERᵢ). f ~ Triangular(1.0, 2.0, 2.53) bps, where the upper end comes from the 10-K. The cap c = 1/3 is an assumption: an issuer won't hand more than a third of its own fee to the index provider.
- **Fund size (real covariance):** AUM follows a multivariate geometric Brownian motion with zero expected return. Σ is estimated from 2026 daily log returns (annualized; e.g. EIDO σ = 33.5%, IEMG σ = 28.5%).
- **Revenue:** fees run from τᵢ + Lᵢ to T, discounted at r = 8%. The close lag Lᵢ ~ LogNormal(ln 0.5 yr, 0.5) is an assumption.

For the optimizer, the value of a win is approximated by **Vᵢ = fᵢ·AUMᵢ·(e^{−r(T/2+L)} − e^{−rT})/r**. The Monte Carlo then values every simulated path exactly.

### 3.3 Optimization with a risk penalty
The probability of no win at all is

$$P_0(h) = \prod_i (1-P_i) = \exp\!\Big(-T\sum_i \lambda_i(h_i)\Big)$$

so −log P₀ is additive across funds. The planner solves

$$\max_{h \ge 0} \; \sum_i V_i P_i(h_i) \;-\; \theta \log P_0(h) \quad \text{s.t.} \quad \sum_i h_i = H$$

θ ≥ 0 is the dollar value placed on reducing the chance of winning nothing (θ = 0 means pure expected value).

**Concavity:** λᵢ(h) is increasing and concave in h, and 1 − e^{−Tx} is increasing and concave in x. A concave, increasing function of a concave function is concave, so the objective is a sum of concave single-variable terms. With a linear constraint, the **KKT conditions are necessary and sufficient**.

**KKT (water-filling):** with multiplier μ on the budget,

$$\lambda_i'(h_i)\,T\,\big[V_i e^{-\lambda_i(h_i)T} + \theta\big] = \mu \;\; \text{if } h_i > 0, \qquad \le \mu \;\; \text{if } h_i = 0,$$

where λᵢ'(h) = λ₀ s gᵢ Mₖ/κₖ · e^{−h/κₖ}. The left side decreases in hᵢ, so each hᵢ(μ) comes from a 1-D root-find, and μ comes from bisection on Σhᵢ(μ) = H.

**Verification:**
- The solution uses exactly 160.0 hours.
- 0 of 20,000 random feasible plans did better.
- An independent 0.1-hour greedy solver agrees to within 0.06 hours per fund.

**Choosing θ (risk rule, assumption):** among plans that keep at least 75% of the maximum expected value, pick the one with the lowest simulated P(no win). This lands at θ\* ≈ $8.9M.

### 3.4 Monte Carlo (100,000 paths, common random numbers)
Each path draws:
1. λ₀ from its Gamma posterior (parameter uncertainty)
2. the fee level f
3. a pitch-quality multiplier per track, q ~ 2·Beta(4,4), which scales M. This correlates wins inside a track.
4. correlated AUM paths from Σ
5. win times τᵢ and close lags Lᵢ

Every plan sees the same random draws, so differences between plans are not sampling noise.

## 4. Results

| Plan (160 h) | E[3-yr PV] | P(no win) | E[wins] | P95 PV |
|---|---|---|---|---|
| Max expected value (θ = 0) | **$1.15M** | 88.8% | 0.12 | $3.83M |
| **Risk-adjusted optimum (recommended)** | **$0.93M** | **81.7%** | **0.20** | $1.97M |
| Biggest 4 funds only | $1.06M | 88.0% | 0.13 | $4.03M |
| Equal split | $0.66M | 82.8% | 0.19 | $1.73M |
| Indonesia/SE Asia only | $0.42M | 81.9% | 0.20 | $0.32M |
| No sales effort (baseline) | $0.41M | 92.1% | 0.08 | $0.25M |

**Readings:**
1. **The switch market is thin.** With no effort, there is a 92% chance that none of the 18 funds moves to S&P within 3 years. That is consistent with only ≈280 switches in 30+ years of U.S. ETFs.
2. **Sales effort pays.** The recommended plan adds **$0.52M of expected PV**, about **$3,200 per sales hour**, over doing nothing.
3. **Risk trade-off.**
   - The recommended plan keeps **81% of the maximum expected value** and raises expected wins by **70%** (0.12 → 0.20).
   - It cuts P(no win) by 7 points.
   - The pure expected-value plan relies on two mega-funds and is a lottery ticket.
4. **The analytic frontier sits left of the simulated points** in charts/frontier.png. The simulation adds close lags, parameter uncertainty and correlated pitch quality, all of which raise P(no win). The ranking of plans is the same in both.

## 5. Recommended allocation

| Fund | Track | Hours | P(win, 3 yr) | Why |
|---|---|---|---|---|
| IEMG | A | 38 | 2.1% | $139.6B: largest fee pool at 2 bps (the 3 bps cap doesn't bind) |
| VWO | A | 32 | 2.0% | $113.1B; Vanguard has switched index providers before (2012–13) |
| EWS | B | 21 | 4.0% | Best Track B odds; $749M clears the cost threshold |
| EIDO | B | 20 | 3.6% | Direct Indonesia fit; supported by the author's EIDO pricing study |
| VNM | B | 17 | 2.8% | SE Asia fit. Caveat: MarketVector is VanEck's own index business, so real switch odds are likely lower than modeled |
| THD | B | 16 | 2.6% | SE Asia fit |
| EWM | B | 10 | 1.4% | Smaller; lower cost feasibility (g = 0.50) |
| EEM, EPHE, EMXC | A/B | 8 total | ≤1% | Marginal hours only |
| Others (EWY, INDA, EWT, AAXJ, SCHE, IDX, ASEA, FLAX) | – | 0 | base rate | Marginal value per hour falls below μ\* |

**Strategy in one sentence:** spend about 44% of the time on the two largest core emerging-market funds for upside, and about 50% on five Southeast Asian country funds for the best odds and faster closes. Skip the middle.

## 6. Sensitivity (recommended plan, base $0.95M at 40k paths)
| Driver (low / high) | E[PV] |
|---|---|
| Switch base rate × 0.5 / × 1.5 | $0.48M / $1.39M |
| Sales lift M (A 1.5, B 3) / (A 6, B 12) | $0.68M / $1.44M |
| Close lag 1.0 / 0.25 yr | $0.60M / $1.17M |
| Fee mode 1.5 / 2.4 bps | $0.86M / $1.00M |
| AUM volatility × 1.5 / × 0.5 | $0.95M / $0.94M |

The answer depends most on **how often funds switch** and **how much selling moves that rate**. It barely depends on market volatility, because zero-drift GBM preserves expected AUM. Fee level matters less because the 1/3-of-fee cap binds for the cheapest funds.

## 7. Learning from the pipeline (Bayesian update)
- **Base rate:** the 280 historical switches dominate, so a few prospect-years barely move the Gamma posterior. Real learning has to come from the sales lift.
- **Track B conversion:** the prior is matched to the model by method of moments, giving Beta(1.56, 81.4), mean 1.9% over 3 years. After real outcomes:

| Prospects worked | Wins | Posterior mean | 90% interval |
|---|---|---|---|
| 0 | 0 | 1.9% | 0.2%–4.8% |
| 5 | 0 | 1.8% | 0.2%–4.5% |
| 5 | 1 | 2.9% | 0.7%–6.3% |
| 10 | 1 | 2.8% | 0.7%–6.0% |
| 10 | 2 | 3.8% | 1.2%–7.6% |

**Decision rule:** recalibrate M_B to the posterior and rerun the optimizer. One win in the first five Track B prospects raises the estimated conversion by about 50%. That justifies shifting hours toward Track B.

## 8. Strategic implication beyond the model
Because switching an existing fund is so rare, the bigger opportunity is probably **new launches**: issuers launched 757 U.S. ETFs in 2024 alone (ICI). The next version of this model should add a launch channel, with the hazard of an issuer launching a new EM/Asia fund and choosing S&P at launch. The natural pitch is "launch your next Asia fund on S&P," not "switch your flagship."

## 9. Limitations
- M, κ, the 1/3 fee cap, the close lag, the 8% discount rate, the 1/3 proportional switch split and the θ rule are assumptions. Each is labeled and tested in sections 3 and 6.
- The 280 switches include changes within the same provider, so λ₀ is an upper bound for switches between providers.
- The 2.53 bps fee is a blended upper bound: it includes mutual-fund fees and the giant S&P 500 funds.
- One year of daily data (2026) estimates Σ with error. EWY's 64% volatility reflects an unusual year.
- Deals are modeled one fund at a time. In reality a single issuer relationship (BlackRock runs 12 of the 18) may decide several funds together, which would make wins even more correlated than modeled.
