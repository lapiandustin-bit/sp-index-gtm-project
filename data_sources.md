# Data sources

All checked on 2026-12-31 unless noted.

| Data | Where it's used | Source |
|---|---|---|
| ETF fund name, issuer, AUM, expense ratio, index tracked (20 funds) | `prospect_list.csv`, workbook, model | stockanalysis.com ETF pages, e.g. https://stockanalysis.com/etf/eido/ (one link per fund in the CSV) |
| Daily adjusted closes, Jan 2 – Dec 30, 2026, 18 funds | `data/fund_adjclose_2026.csv`, volatility and covariance | Yahoo Finance chart API (query1.finance.yahoo.com/v8/finance/chart/{ticker}) |
| SPY daily prices 2026 | beta to SPY | Yahoo Finance historical data, downloaded by the author |
| ≈280 U.S. ETF index switches; >$100K refile cost; 1–3 bps savings; ~$250M break-even | switch base rate, cost feasibility | Nasdaq, "US ETF Index and Benchmark Switches", https://www.nasdaq.com/docs/us-etf-index-and-benchmark-switches (data to 9/30/2025) |
| U.S. ETF counts by year (e.g. 3,637 at year-end 2024); 757 launches in 2024 | fund-years denominator, launch insight | ICI 2025 Investment Company Fact Book, ch. 4, https://icifactbook.org/pdf/2025-factbook-ch4.pdf; ICI, https://www.ici.org/25-view-factbook-takeaways |
| Indices asset-linked fees $1,206M (2025), $1,046M (2024); average ETF AUM $4.772T (2025), $3.836T (2024) | implied fee rate ≤ 2.53 bps | S&P Global FY2025 Form 10-K, https://www.sec.gov/Archives/edgar/data/64040/000006404026000013/spgi-20251231.htm |
| ~1/3 of total ETF assets track S&P DJI indices | split of switches to S&P | S&P DJI capabilities brochure, https://www.spglobal.com/spdji/en/documents/brochure/brochure-spdji-capabilities.pdf |
| Vanguard moved funds from MSCI to new benchmarks (announced Oct 2012) | precedent | MoneySense, https://www.moneysense.ca/?p=46628 |
| EIDO premium/discount and stale-price findings | sales kit | Author's study, https://github.com/lapiandustin-bit/eido-etf-project |

| 2026 daily prices: 23 country ETFs (EWC, EWU, EWG, EWQ, EWI, EWJ, MCHI, INDA, EWZ, EWW, EWY, EWA, KSA, EZA, TUR, ARGT, EIDO, EZU, VNM, EWM, THD, EWS, EPHE) and USD/IDR | `data/country_adjclose_2026.csv` | Yahoo Finance chart API. VNM, EWM and THD were also downloaded by the author and match to within $0.005 |
| XISC.JK (Premier ETF Indonesia State-Owned Companies), IDR, Dec 30, 2025 – Dec 29, 2026 | `data/xisc_jk_2026.csv` | Yahoo Finance historical data, downloaded by the author |
| Political event dates and context | `country_comparison.md` | News sources listed at the end of that file |

**Derived numbers**
- Fund-years ≈ 37,730: trapezoid integration of interpolated ICI ETF counts, 1993 to 9/2025. The 2025 count is extrapolated at 2024's growth.
- Switch hazard = 280 / 37,730 = 0.742% per year. Gamma posterior 90% interval: 0.671%–0.817%.
- Implied S&P fee = 1,206 / 4,772,000 = 2.53 bps (2025); 1,046 / 3,836,000 = 2.73 bps (2024).
