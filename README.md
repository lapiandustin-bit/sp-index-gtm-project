# Go-to-Market Plan: S&P Indonesia / ASEAN Index

A sales strategy and quant project. Which ETF issuers should an index provider pitch for an Indonesia / ASEAN benchmark, how should limited sales hours be split, and what is the plan worth once risk is counted?

*Student portfolio project, not affiliated with S&P Dow Jones Indices. Not investment advice. The product is hypothetical. All market inputs are real public data (see [`data_sources.md`](data_sources.md)). Behavioral inputs are labeled assumptions with sensitivity tests.* See [COMPLIANCE.md](COMPLIANCE.md) for disclosures, comparison caveats and data use.

![Assets by index provider](charts/assets_by_provider.png)

## Market findings (real data)
- **$374B** sits in 20 U.S.-listed Asia/EM ETFs. MSCI tracks **61%**, FTSE Russell **33%**, and S&P DJI **4%** (one fund, SPEM, $15.6B). Provider HHI = 4,888, highly concentrated.
- **BlackRock** runs 12 of the 20 funds. Bigger funds charge lower fees: about −9.4 bps of expense ratio per 10× AUM (R² = 0.19, p = 0.06).
- **Index switches are rare:** about 280 in U.S. ETF history over about 37,700 fund-years, or **0.74% per year** (Nasdaq; ICI).
- **S&P's blended asset-linked fee** is at most **2.53 bps** of ETF AUM (S&P Global FY2025 10-K).

## Quant model
A Poisson-hazard win model with a Bayesian base rate, real covariance of fund sizes, and a concave optimizer solved by **KKT water-filling**, evaluated with **100,000 Monte Carlo paths**.

![Risk-return frontier](charts/frontier.png)

| Plan (160 sales hours) | Expected 3-yr PV | P(no win) | Expected wins |
|---|---|---|---|
| Max expected value | $1.15M | 88.8% | 0.12 |
| **Risk-adjusted optimum (recommended)** | **$0.93M** | **81.7%** | **0.20** |
| Equal split | $0.66M | 82.8% | 0.19 |
| No sales effort | $0.41M | 92.1% | 0.08 |

**Strategy:**
- Put about 44% of hours on the two largest core EM funds (IEMG, VWO) for upside.
- Put about 50% on five SE Asian country funds (EWS, EIDO, VNM, THD, EWM) for the best odds.
- Skip the middle.
- Selling adds about **$3,200 of expected value per hour**.

Because switches are so rare, the bigger opportunity is pitching S&P for **new fund launches** (757 U.S. ETFs launched in 2024).

Full math, derivation and verification: [`quant_analysis.md`](quant_analysis.md)

## Southeast Asia vs. G7 / G20 (2026)
Real 2026 data for 24 country ETFs, a one-factor model separating global from country-specific risk, and event studies of political shocks.

![Country risk and return](charts/country_risk_return.png)

- **Indonesia** was the worst of 24 (−44% in USD). 78% of its risk was country-specific; MSCI's reclassification proposal alone moved it −16% abnormal (t = −7.6).
- **Thailand** had the best return per unit of risk (+14%, 0.64).
- Country-specific share of daily risk: **G7 29%** vs. **G20 non-G7 55%** vs. **SE Asia 60%**.
- Largest political shock: Brazil's election, −19% abnormal in one day.

Full write-up with sources: [`country_comparison.md`](country_comparison.md)

## Scenario probabilities (educational)
A block-bootstrap simulation (20,000 one-year paths) of a hypothetical $10,000 under four scenarios: neutral, 2026 repeats, global shock, and local political shock.

![Scenario loss probability](charts/scenario_loss_probability.png)

In the neutral case, a single-country Indonesia position has a **42%** chance of losing more than 10% in a year, vs. **24%** for an equal-weight ASEAN basket and **24%** for SPY. These options differ in risk, diversification, liquidity and fees. Probabilities are hypothetical and exclude trading costs and taxes. Results: `scenario_probabilities.csv`.

> **Disclaimer:** This is an educational analysis of historical data, not investment advice. Past returns don't predict future results, and every option shown can lose money.

## What's in the repo
| File | What it is |
|---|---|
| `prospect_list.csv` | 20 ETFs: issuer, AUM, expense ratio, index tracked, provider, source link |
| `data/fund_adjclose_2026.csv` | 2026 daily adjusted prices for 18 prospects + SPY |
| `SP_Index_GTM_Workbook.xlsx` | Prospect scoring, issuer summary, two-track campaign tracker, licensing model (all formulas) |
| `quant_analysis.md` | Model specification, KKT derivation, results, sensitivity, Bayesian update, limitations |
| `quant_results.json`, `quant_strategy_table.csv` | Model outputs, including hours and win probability per fund |
| `sales_kit.md` | One-pager, sales FAQ, first-call talking points |
| `country_comparison.md`, `country_stats_2026.csv`, `country_event_study_2026.csv` | SE Asia vs. G7/G20 analysis and outputs |
| `data/country_adjclose_2026.csv`, `data/xisc_jk_2026.csv` | 2026 prices for 24 country ETFs, USD/IDR, and XISC.JK (IDX) |
| `scenario_probabilities.csv`, `scenario_results.json` | One-year outcome probabilities by option and scenario |
| `data_sources.md` | Every real input with its link |
| `charts/` | Market share, frontier, strategy comparison, distribution, tornado, real risk |
| `scripts/` | `quant_model.py`, `build_xlsx.py`, `make_chart.py` |

## Reproduce
```bash
pip install numpy pandas scipy matplotlib openpyxl
python scripts/quant_model.py     # ~10 seconds, seeded
python scripts/build_xlsx.py
python scripts/country_comparison.py
python scripts/scenario_probabilities.py
```

## Related
EIDO ETF pricing study: [github.com/lapiandustin-bit/eido-etf-project](https://github.com/lapiandustin-bit/eido-etf-project)
