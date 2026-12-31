# Southeast Asia vs. G7 and G20 in 2026: Returns, Risk and Political Shocks

*Code: `scripts/country_comparison.py`. Data: 2026 daily adjusted closes in USD for 24 U.S.-listed country ETFs (Yahoo Finance; the author's uploads of VNM, EWM and THD match to within $0.005), plus XISC.JK, an Indonesia-listed state-owned-companies ETF priced in IDR, and USD/IDR. Window: Jan 2 – Dec 30, 2026, 249 daily returns. Student project; descriptive, not investment advice.*

**Coverage.**
- **G7:** U.S. (SPY), Canada, UK, Germany, France, Italy, Japan.
- **G20 non-G7:** China, India, Brazil, Mexico, South Korea, Australia, Saudi Arabia, South Africa, Turkey, Argentina, Indonesia, and the Euro area (proxy for the EU). Russia is excluded because no U.S.-listed Russia ETF has traded since 2022.
- **Southeast Asia (non-G20):** Vietnam, Malaysia, Thailand, Singapore, Philippines.

---

## 1. Scoreboard

| Rank | Country | Group | 2026 return (USD) | Volatility | Max drawdown | Return / vol | Share of risk that is country-specific |
|---|---|---|---|---|---|---|---|
| 1 | South Korea | G20 | **+36.8%** | 63.7% | −43.8% | 0.58 | 47% |
| 2 | Thailand | SE Asia | **+14.4%** | 22.4% | −14.2% | **0.64** | 55% |
| 3 | Japan | G7 | +11.4% | 23.4% | −16.0% | 0.49 | 28% |
| 4 | United States | G7 | +8.0% | 15.9% | −11.6% | 0.50 | 34% |
| 5 | Canada | G7 | +7.6% | 15.8% | −12.4% | 0.48 | 36% |
| 6 | United Kingdom | G7 | +5.8% | 16.6% | −9.9% | 0.35 | 37% |
| 7 | Australia | G20 | +4.9% | 19.1% | −14.3% | 0.26 | 25% |
| 8 | Mexico | G20 | +4.2% | 22.4% | −14.8% | 0.19 | 40% |
| 9 | Italy | G7 | +3.9% | 20.8% | −15.9% | 0.19 | 26% |
| 10 | Singapore | SE Asia | +0.2% | 16.6% | −22.3% | 0.01 | 46% |
| 11 | Euro area | G20 | 0.0% | 19.4% | −14.5% | 0.00 | 16% |
| 12 | Germany | G7 | −2.5% | 19.4% | −14.5% | −0.13 | 25% |
| 13 | Brazil | G20 | −2.9% | 37.5% | −34.5% | −0.08 | 66% |
| 14 | Malaysia | SE Asia | −4.4% | 14.9% | −18.2% | −0.29 | 60% |
| 15 | France | G7 | −4.6% | 18.4% | −14.7% | −0.25 | 29% |
| 16 | India | G20 | −6.3% | 16.4% | −16.8% | −0.38 | 69% |
| 17 | Saudi Arabia | G20 | −6.4% | 15.3% | −15.8% | −0.42 | 73% |
| 18 | Philippines | SE Asia | −11.3% | 20.0% | −26.2% | −0.57 | 71% |
| 19 | Turkey | G20 | −11.9% | 28.0% | −33.8% | −0.43 | 70% |
| 20 | South Africa | G20 | −12.9% | 34.3% | −29.5% | −0.38 | 27% |
| 21 | Vietnam | SE Asia | −21.0% | 23.2% | −23.7% | −0.91 | 78% |
| 22 | Argentina | G20 | −21.6% | 28.9% | −37.1% | −0.75 | 52% |
| 23 | China | G20 | −23.2% | 19.3% | −27.9% | −1.20 | 59% |
| 24 | Indonesia | G20 / SE Asia | **−44.1%** | 33.5% | **−49.1%** | **−1.32** | **78%** |

**Group medians**

| Group | Return | Volatility | Max drawdown | Country-specific share of risk |
|---|---|---|---|---|
| G7 | +5.8% | 18.4% | −14.5% | **29%** |
| G20 non-G7 | −6.3% | 25.2% | −28.7% | **55%** |
| SE Asia non-G20 | −4.4% | 20.0% | −22.3% | **60%** |

**Takeaway:** in G7 markets about 70% of daily risk moved with the world. In Southeast Asia and the other G20 emerging markets, more than half of daily risk was local, the bucket where politics, policy and currency live.

## 2. The model
For each country *i* and day *t*: **rᵢ,ₜ = aᵢ + bᵢ·r_W,ₜ + eᵢ,ₜ**, where r_W is the equal-weighted daily return of the 19 G20 country ETFs (the global factor).

- **R²** is the share of variance explained by the global factor. **1 − R²** is the country-specific share.
- **Return decomposition (log returns):** Σrᵢ = bᵢ·Σr_W (global part) + [T·aᵢ + Σeᵢ] (country-specific part). See charts/country_decomposition.png.
- **Event study:** for each political event, a and b are re-estimated on the 120 trading days before it. The abnormal return is AR = r − (a + b·r_W), and t = CAR / (σₑ·√days).

The global factor is an equal-weighted basket of country ETFs, not a cap-weighted world index. Its log return for 2026 was slightly negative, while cap-weighted world stocks rose. That is why the "global part" bars are small and negative for everyone.

## 3. Political events: what the numbers say

| Event | Fund | Window | Raw return | Abnormal return | t-stat |
|---|---|---|---|---|---|
| Brazil: Lula wins runoff (Oct 25) | EWZ | Oct 26 | −19.8% | **−19.0%** | **−13.6** |
| MSCI proposes Indonesia reclassification (Oct 15) | EIDO | Oct 16–19 | −17.7% | **−16.1%** | **−7.6** |
| Iran war begins (Feb 28) | THD | Mar 2–4 | −10.3% | −9.4% | −4.3 |
| Iran war begins | EWY | Mar 2–4 | −11.2% | −6.8% | −2.6 |
| Iran war begins | EPHE | Mar 2–4 | −5.4% | −4.8% | −2.7 |
| Iran war begins | SPY | Mar 2–4 | −0.1% | +3.2% | +3.7 |
| Iran war begins | KSA | Mar 2–4 | +0.8% | +3.6% | +1.9 |
| FTSE confirms Vietnam EM upgrade (Apr 7) | VNM | Apr 8 | +6.4% | +3.8% | +2.7 |
| Thailand election: Bhumjaithai wins (Feb 8) | THD | Feb 9 | +4.4% | +3.3% | +2.4 |
| Malaysia: BN quits Anwar government (Dec 21) | EWM | Dec 21–22 | +1.4% | +0.9% | +1.0 |

|t| > 2 is roughly significant at the 5% level. Full table: `country_event_study_2026.csv`.

### Indonesia (worst of 24)
- Reuters described Indonesia as the world's weakest major market in 2026 [1]. **78% of EIDO's daily risk was country-specific**, the highest share alongside Vietnam. The country-specific part explains −54 of its −58 log-point loss.
- **What happened:**
  - Reporting tied the loss of investor trust to unorthodox policy, including moving commodity exports under a sovereign fund that reports to President Prabowo [1].
  - In January, the nomination of the president's nephew to the central bank board raised questions about central bank independence [2].
  - On October 15, MSCI proposed reclassifying Indonesia from Emerging to Standalone. The local market had its biggest one-day fall since 1998 [3][4]. In the model, that is EIDO's −16% abnormal move (t = −7.6), the second-largest political shock in the sample.
- **Currency:** USD/IDR went from 16,668 to 18,483 in the data, so the rupiah lost **9.8%** against the dollar. Reports say it fell past its 1997–98 crisis level despite five central bank rate hikes [5].
- **Local check (your XISC.JK file):** the state-owned-companies ETF fell **−16.4% in rupiah**, or about **−25.4% in dollars**. That is milder than EIDO, but it is **thinly traded**: 82 of 239 days had zero volume and the price didn't change on 43% of days. So its returns are stale and its 58.6% measured volatility comes from jumpy trades, not real liquidity.

### Vietnam (−21%, despite good news)
- The policy news was positive. FTSE Russell confirmed in April that Vietnam's upgrade to Secondary Emerging Market would take effect September 21 [6]. In the same week, Communist Party chief To Lam was also elected president, concentrating the top party and state roles in one person [7].
- The upgrade gave VNM a +3.8% abnormal day (t = 2.7), but the fund still lost 21% over the year, with 78% country-specific risk.
- The drivers of the full-year decline were **not researched here**. Note that VNM tracks a MarketVector index; the result should not be read as the whole Vietnamese market.

### Thailand (best in Southeast Asia, best return per unit of risk overall)
- In the February 8 election, the Bhumjaithai Party of caretaker PM Anutin won about 194 of 500 seats [8]. Analysts read the result as stability and policy continuity [9]. THD gained +3.3% abnormal (t = 2.4).
- The war then hit Thailand hardest of all funds tested (−9.4% abnormal, t = −4.3). Local coverage noted the selloff erased most of the post-election rally [10].
- Thailand still finished +14.4%, with a return per unit of risk of 0.64, the highest of all 24.

### Malaysia (calm until December)
- Malaysia had been seen as a stable, tech- and data-center-driven market [11].
- On December 21, the Barisan Nasional coalition withdrew its support for PM Anwar Ibrahim and its ministers left the cabinet [12]. Anwar kept an estimated 126 of 222 MPs, and the local index fell only 0.4% [13]. The model agrees: EWM's abnormal return was not significant (t = 1.0).
- The bigger drag came earlier: the index had fallen about 13% since late August, amid political and AI-investment worries [14].

### G7 and other G20 context
- **The global shock was the Iran war,** which began with the February 28 U.S.–Israeli strikes [15]. Even so, world stocks ended about 7% higher and the dollar rose 9% [16].
  - The model shows the dollar-safe-haven pattern: SPY had a +3.2% abnormal return versus the world factor in the war's first week (t = 3.7).
  - Oil importers in Asia (Thailand, Korea, the Philippines) fell the most. Oil exporter Saudi Arabia was positive.
- **South Korea** was the most extreme: the KOSPI more than doubled by midyear on AI and chips, then fell back, yet still led G20 benchmarks for the year [17]. EWY's 64% volatility and 2.7 beta to SPY make it the riskiest fund in the sample.
- **Japan** led the G7. Analysts credited AI and chip investment, defense spending, shipbuilding and governance reform [18].
- **Brazil** had the year's largest single political shock. Lula's surprise runoff win over Flávio Bolsonaro, after a first round that had pointed to a Bolsonaro win, set off a sharp selloff, with the iShares Brazil ETF down about 25% in early trading [19][20]. It closed −19.8% on the day, an abnormal −19.0% (t = −13.6).
- **China, Argentina, Turkey and India** were also weak, with mostly country-specific risk. Their political backgrounds were **not researched** for this report.

## 4. What it means for the S&P Indonesia/ASEAN index pitch
1. **Political risk is the main risk in this region.** 60% of Southeast Asian daily risk was country-specific, versus 29% in the G7. A diversified **ASEAN** index cuts that: in 2026, Thailand's +14% offset Vietnam's −21%. A single-country Indonesia index cannot. This supports leading the pitch with an ASEAN or EM-sleeve product (see `quant_analysis.md`).
2. **Index-provider decisions are themselves political events for markets.** MSCI's proposal on Indonesia moved EIDO −16% abnormal in two days, and FTSE's confirmation on Vietnam moved VNM +3.8%. For an index sales team, that means clear, rules-based country-classification methodology is part of the product.
3. **Currency is part of the country story.** For U.S.-listed funds, the rupiah's −9.8% was a large slice of Indonesia's dollar loss. A USD-hedged index variant could be a sales angle for U.S. issuers.

## 5. Limitations
- One year of data. 2026 was dominated by a war, so these risk shares may not hold in calmer years.
- Country ETFs are imperfect country proxies: VNM tracks MarketVector, EIDO tracks MSCI capped weights, and the EZU euro-area fund stands in for the EU.
- The "country-specific" part mixes politics with sectors, currency and flows. Event studies isolate politics only on specific dates.
- XISC.JK is illiquid, so its prices are stale on many days.
- Political summaries cover only the events cited above. Other countries' politics were not reviewed. This report describes reported events and market reactions and takes no position on any government or party.

## Sources
1. Reuters via The Star, "Prabowo's populist policies propel a 'doom-loop' in Indonesian markets," Jun 2026 — https://www.thestar.com.my/aseanplus/aseanplus-news/2026/06/09/prabowo039s-populist-policies-propel-a-039doom-loop039-in-indonesian-markets
2. Trading Economics, Indonesia market news, Jan 20, 2026 — https://tradingeconomics.com/indonesia/stock-market/news/518201
3. World Today News, "IHSG fell 40.78% year-to-date in 2026," Dec 30, 2026 — https://www.world-today-news.com/ihsg-fell-40-78-year-to-date-2026-msci-pressure-foreign/
4. CNBC TV18 via TradingView, "Indonesia market falls 11%, most since 1998," Oct 2026 — https://www.tradingview.com/news/cnbctv:d6a27f0a8094b:0/
5. Seoul Economic Daily, Dec 31, 2026 — https://en.sedaily.com/world/2026/12/31/indonesia-to-vet-resource-export-deals-under-microscope
6. Investing.com, "Vietnam upgraded to FTSE emerging market status in September," Apr 17, 2026 — https://uk.investing.com/news/company-news/vietnam-upgraded-to-ftse-emerging-market-status-in-september-93CH-4613442
7. Bloomberg via Yahoo Finance, "Vietnam stocks rally after FTSE upgrade nod," Apr 2026 — https://ca.finance.yahoo.com/news/ftse-confirms-vietnam-entry-emerging-002750939.html
8. Kaohoon International, Feb 2026 — https://www.kaohooninternational.com/markets/576488
9. Bangkok Post, "Analysts raise SET outlook following Bhumjaithai victory," Feb 2026 — https://www.bangkokpost.com/business/investment/3193899/analysts-raise-set-outlook-following-bhumjaithai-victory
10. Trading Economics, Thailand market news, 2026 — https://tradingeconomics.com/thailand/stock-market/news/524220
11. Bloomberg via Taipei Times, Dec 26, 2026 — https://www.taipeitimes.com/News/editorials/archives/2026/12/26/2003870108
12. Business Recorder, "Malaysian stocks, ringgit hit over 1-year lows," Dec 22, 2026 — https://www.brecorder.com/news/40454666/malaysian-stocks-ringgit-hit-over-1-year-lows
13. Rates.my, "BN quits government," Dec 2026 — https://rates.my/insights/bn-quit-government-stocks
14. Matrix News, Dec 2026 — https://web.matrixnews.in/news/r5gngojlqgtg2/political-strains-and-us-chip-curbs-weigh-on-malaysias-investor-appeal
15. Stimson Center, "Global Markets and the Strait of Hormuz," 2026 — https://www.stimson.org/2026/global-markets-and-the-strait-of-hormuz-the-economic-shockwaves-of-the-iran-war/
16. Reuters via Investing.com, "Markets in 2026: Bombs, bonds and bots," Dec 30, 2026 — https://www.investing.com/news/economy-news/markets-in-2026-bombs-bonds-and-bots-5107292
17. Korea JoongAng Daily, Dec 2026 — https://www.koreajoongangdaily.com/business/a-roller-coaster-year-for-the-kospi-record-highs-historic-plunges-and-still-a-2287-percent-gain/13048167
18. Zero Equilibrium, 2026 global equity review, Dec 2026 — https://0equilibrium.substack.com/p/zero-equilibrium-macro-and-markets-c72
19. Reuters via Yahoo Finance, "Analysts forecast Brazil market falls after Lula turnaround win," Oct 26, 2026 — https://ca.finance.yahoo.com/news/analysts-forecast-brazil-market-falls-100956609.html
20. CNBC, "Brazil election 2026: Lula wins historic fourth term," Oct 26, 2026 — https://www.cnbc.com/2026/10/26/brazil-lula-win-presidential-election-runoff-vote.html
