# LinkedIn Posts — Ghana Health & Air Pollution/Climate Research Funding in OpenAlex

Three publication-ready LinkedIn posts grounded strictly in the verified OpenAlex pilot data (no overclaiming, all caveats respected). Attach either a screenshot/screen-recording of the interactive map (`docs/index.html`) or the static charts (`outputs/fig1–fig3`).

---

## Post 1 — Flagship Post: Ghana's Health Research Funding Visibility (General Audience + OpenAlex Reviewers)

**Best visual to attach:** Screen recording (10–15 sec) toggling the interactive map (`docs/index.html`) or `outputs/fig2_domestic_vs_foreign.png` + `outputs/fig3_top_funders.png`.

**Copy:**

Who actually funds health research in Ghana — and how much of it is visible in open data?

Over the past few days, I built a reproducible proof of concept using the OpenAlex API across **17,801 Ghana-affiliated Health Sciences papers (2015–2024)** and the `/awards` endpoint.

Four findings stood out:

1. **6 in 10 papers have no recorded funder.** Only **40%** of Ghana-affiliated health works name at least one funder in OpenAlex. Absolute funded output more than doubled (430 works in 2015 → 974 in 2024), while unrecorded/unfunded output grew even faster.
2. **Foreign funders dominate — even after removing mega-consortia.** Papers with >20 authors are just **4.8%** of works yet generate **40.4%** of all funder–work links. Even after capping at ≤20 or ≤10 authors, funders based abroad still account for **84% to 87%** of links (91% uncapped).
3. **"Domestic funders" are mostly universities.** OpenAlex lists only **16** funders based in Ghana, and **97.3%** of domestic health links come from universities and university institutes (University of Ghana, KNUST, Noguchi, UHAS, UCC) — institutional support rather than dedicated national health research grantmakers.
4. **Grant records show a sharp metadata divide.** All **215** award records attributed to Ghanaian funders currently have **0%** populated for award amount, start year, lead investigator, and awarded institution. Meanwhile, **585** awards held by Ghanaian institutions carry strong metadata (**86%** include `amount_usd`; **99.8%** list a lead investigator), yet only **19%** link to any published paper.

None of this means African-funded research isn't happening — it shows where open bibliometric infrastructure still has blind spots, and where targeted data-quality work can make global health funding genuinely measurable.

Explore the interactive funding-flow map and open code here:
- Interactive map: https://niiattey.github.io/research_fund_hub/
- Code, CSVs & OpenAlex data-quality issue log: https://github.com/niiattey/research_fund_hub

Built with @OpenAlex data as a proof of concept for an open, reproducible global health research funding landscape.

#GlobalHealth #OpenScience #OpenAlex #Epidemiology #HealthResearch #Ghana #Bibliometrics #DataEquity

---

## Post 2 — Dedicated Air Pollution & Climate-Health Post (Your Core Research Niche)

**Best visual to attach:** Screenshot of the interactive map switched to the **"Air Pollution & Climate Health (Domain 3 Blind Spot)"** tab (showing the yellow callout banner + funding arcs into Ghana).

**Copy:**

A surprising discovery while mapping Ghana's health research funding in OpenAlex:

If you filter OpenAlex for **Health Sciences (Domain 4)**, you miss **100%** of Ghana's air pollution and climate-health research.

Every one of OpenAlex's 9 air quality and climate-health topics — including *"Air Quality and Health Impacts"* and *"Climate Change and Health Impacts"* — sits inside **Physical Sciences (Domain 3)**, not Health Sciences.

When I pulled those 9 topics for Ghana (2015–2024) separately:

- **Output grew 16× in a decade:** from 4 papers in 2015 to 67 in 2024 (266 primary works; 411 when counting air/climate-health as any topic).
- **Funding visibility is even lower:** only **37.6%** (100 of 266) name a funder.
- **Foreign reliance stays near 90% even for small teams:** **90.8%** of funder links come from abroad (led by the UK MRC, Wellcome Trust, US NIEHS, Fogarty/NIH, and Canada's IDRC) — and unlike general health research, excluding >20-author mega-consortia barely moves the needle (**89.8%** foreign).

As someone working on PM₂.₅ exposure, air quality sensor networks, and child health across Ghana and sub-Saharan Africa, this matters for two reasons:

1. **Methodologically:** Domain-level filters silently erase environmental health from global health funding portfolios — topic-level crosswalks (to HRCS and GBD risk factors) are essential.
2. **For equity:** Environmental risks like air pollution are among the fastest-growing health threats in West African cities, yet domestic funding visibility remains minimal.

You can toggle between **All Ghana Health Sciences** and **Air Pollution & Climate Health** in the interactive map here: https://niiattey.github.io/research_fund_hub/

Full reproducible Python scripts & data: https://github.com/niiattey/research_fund_hub

#AirPollution #ClimateAndHealth #EnvironmentalHealth #PM25 #OpenAlex #OpenScience #Ghana #GlobalHealth #Epidemiology

---

## Post 3 — Short "Data-Quality & Methods" Thread / Carousel Hook (For Data Scientists & Research Managers)

**Best visual to attach:** Screenshot of the bottom Evidence Dashboard tabs (Lag Check + Award Completeness).

**Copy:**

3 traps we caught in a 1-country OpenAlex health funding pilot before scaling globally:

1. **The "100% filled" illusion:** A naive `notna()` check said 100% of Ghanaian-funder awards had an `institution_awarded`. Inspecting the raw JSON showed they were empty lists `[]` — the real fill rate was **0.0%**.
2. **The mega-consortium skew:** Just **4.8%** of Ghana health papers have >20 authors, yet they produce **40.4%** of all funder–work links. Checking sensitivity to `authors_count` flipped the #1 funder from NIH to University of Ghana.
3. **The metadata lag test:** Ghana's funded share fell from 45% (2015) to 35% (2024). Comparing against Kenya showed a clear 2023–2024 extraction lag across OpenAlex — while Ghana's 2018–2022 divergence still needs journal- and topic-level testing before claiming a cause.

Small pilots save months of wrong conclusions. Every bug, sensitivity check, and OpenAlex data-quality issue is documented openly here: https://github.com/niiattey/research_fund_hub

#DataQuality #OpenAlex #ResearchAnalytics #ReproducibleResearch #Python #OpenData
