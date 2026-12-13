# How visible is Ghana's health research funding in OpenAlex?

Proof of concept for the OpenAlex health research funding landscape proposal (*"Who funds health research, on what, and where?"*). It evaluates funding metadata coverage, domestic versus foreign funder shares, author-count sensitivity, award-record completeness, seed HRCS topic coding, and an **Air Pollution & Climate-Health** deep dive for **Ghana-affiliated works published in 2015–2026** using the live OpenAlex API (data retrieved December 2026; 2025–2026 are incomplete, see below).

- **Live Interactive Map:** [https://niiattey.github.io/research_fund_hub/](https://niiattey.github.io/research_fund_hub/) (source: [`docs/index.html`](docs/index.html)) — switch between **All Ghana Health Sciences (113 funder countries)** and **Air Pollution & Climate Health**, scrub 2015–2026, search any funding institution by name or acronym, click any country to inspect its top OpenAlex funders, and click straight through to read papers on OpenAlex.
- **GitHub Repository:** [https://github.com/niiattey/research_fund_hub](https://github.com/niiattey/research_fund_hub)
- **Data-Quality Issue Log:** [`ISSUES.md`](ISSUES.md)
- **LinkedIn Showcase Drafts:** [`LINKEDIN_POSTS.md`](LINKEDIN_POSTS.md)

---

## Key findings

### 1. Funding metadata coverage — and why the falling share needs caution
Across **25,520** Ghana-affiliated Health Sciences works (2015–2026), **37.5%** (9,558 works) name at least one funder in OpenAlex.

![Funding metadata coverage, Ghana-affiliated health research](outputs/fig1_funding_coverage.png)

- **Absolute funded output grew 3.1×:** works naming ≥1 funder rose from **432** (2015) to **1,352** (2026).
- **Share with a named funder fell from 45.7% (2015) to 30.3% (2026)** because works with no recorded funder grew faster (513 → 3,109).
- **Global comparison:** Between 2018 and 2022 Ghana's funded share slid from **45.7% to 38.3%**, while the share for all Health Sciences works worldwide rose from **17.8% to 23.9%** (`outputs/G_metadata_lag_comparison.csv`).

| Year | Ghana works | Ghana % funded | Global Health % funded |
| --- | ---: | ---: | ---: |
| 2015 | 945 | 45.7% | 15.1% |
| 2018 | 1,260 | 45.7% | 17.8% |
| 2021 | 2,128 | 41.1% | 22.7% |
| 2022 | 2,463 | 38.3% | 23.9% |
| 2024 | 2,797 | 34.7% | 22.4% |
| 2025 *(incomplete)* | 3,414 | 33.5% | 21.7% |
| 2026 *(incomplete, year in progress)* | 4,461 | 30.3% | 20.0% |

> **Caveat on 2025–2026:** funding links are added to OpenAlex months after publication, and the data were retrieved in December 2026, before the year ended. The global share also fell in these two years (23.9% in 2022 → 20.0% in 2026), which points to indexing lag. Treat the last two points as lower bounds; they are shaded as "Incomplete" on the dashboard.

**A missing funder in OpenAlex does not mean the research was unfunded.** Potential reasons for the falling share (to be tested by journal, article type and topic):
1. **Funding is not captured.** OpenAlex reads funding from metadata that publishers deposit with Crossref (plus Europe PMC and funders' own grant databases such as NIH RePORTER), not from the article's Funding/Acknowledgements text, and it can only match funders listed in its registry. If Ghanaian output has shifted toward journals that do not deposit funding, or toward funders missing from the registry, the share falls even if funding has not.
2. **Recent papers are still being linked** (see the caveat above).

> **Case study (author's own paper):** [*Utility of low-cost sensor measurement for predicting ambient PM2.5 concentrations: evidence from a monitoring network in Accra, Ghana*](https://openalex.org/works/W4408285394) (Environmental Science: Atmospheres, 2025, [doi:10.1039/d4ea00140k](https://doi.org/10.1039/d4ea00140k)) acknowledges two funders: the **Clean Air Fund** (Breathe Accra: Data Component Project, grant 001298) and the **US National Institute of Environmental Health Sciences** (U01ES036147). The publisher deposited **no** funding metadata with Crossref. OpenAlex still lists NIEHS and the grant, recovered from NIH's own grant database (award `provenance: nih_exporter`), but the **Clean Air Fund does not exist in OpenAlex's funder list**, so half of the paper's funding is invisible. See [Issue 7](ISSUES.md).

---

### 2. Domestic vs. foreign funders & large-collaboration sensitivity
In the full dataset (25,520 works; 35,205 funder–work links), funders based abroad account for **86.0% to 92.7%** of funder–work links each year (90.4% pooled), domestic Ghanaian funders account for **5.4% to 10.8%** (7.4% pooled), and supranational/unknown-country funders (mostly European Commission / Horizon / FP7 programmes with `country_code: null`, plus a few EU bodies coded `EU`) account for **1.6% to 3.2%** (2.2% pooled).

![Where the named funders are based](outputs/fig2_domestic_vs_foreign.png)

Because "Ghana-affiliated" includes mega-consortium papers with hundreds of authors (e.g., Global Burden of Disease / AMR collaborations), we tested sensitivity to capping `authors_count` (`outputs/F_author_cap_sensitivity.csv`):

| Slice (Ghana Health, 2015–2026) | Works | With funder (%) | Funder links | Domestic | Foreign | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full set (all authors) | 25,520 | 37.5% | 35,205 | 7.4% | **90.4%** | 2.2% |
| ≤20 authors | 24,189 | 35.1% | 21,183 | 11.5% | **85.9%** | 2.7% |
| ≤10 authors | 20,547 | 30.4% | 13,598 | 14.7% | **83.1%** | 2.2% |

- Papers with **>20 authors** are only **5.2%** of works (1,331 papers) yet generate **39.8%** of all funder–work links.
- Removing them doubles the domestic share (7.4% → 14.7% at ≤10 authors) and puts **University of Ghana** at #1 ahead of NIH (1,215 vs. 1,092 links at ≤20 authors), yet **foreign funders still hold 83% to 86% of links**.

![Top 15 funders of Ghana-affiliated health research](outputs/fig3_top_funders.png)

> **Important distinction on "domestic funders":** OpenAlex lists only **16** Ghanaian funders (`country_code: GH`), and **97.3%** (2,523 / 2,592) of domestic health funder links come from **universities and university institutes** (University of Ghana, KNUST, Noguchi Memorial Institute, UHAS, UCC) — institutional support rather than national health research grantmakers. No dedicated Ghanaian national health research funder appears in OpenAlex, illustrating why the main framework explicitly types funders.

---

### 3. Award record completeness (`/awards` endpoint)
Checking real non-empty values (treating empty lists `[]` and all-null dicts as missing; `outputs/E_award_record_completeness_extended.csv`):

| Award set | n | Amount | `amount_usd` | Start year | Lead PI | Institution | `recipient_countries` | Linked to outputs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Awards from Ghanaian funders | 215 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 94.9% *(built-in)* |
| Awards held by Ghanaian institutions | 585 | 86.2% | 86.0% | 99.3% | 99.8% | 100.0% *(by filter)* | 24.3% | 19.0% |

- **Ghanaian-funder awards (n = 215):** Every core metadata field is **0% populated** (`institution_awarded` is stored as `[]`). The 94.9% output linkage is built in: grouping these awards by OpenAlex's `provenance` field shows **all 215** were built from funding metadata attached to papers or datasets, not from funder grant databases (188 `crossref_work_funders`, 19 `europepmc_work_funders`, 6 `crossref_work.grants`, 2 `datacite_work_funders`). An award created from a grant number a paper names carries little beyond the funder and the ID.
- **Awards held by Ghanaian institutions (n = 585):** These come from funders' own grant databases (e.g. 98 `nih_exporter`, 82 `usaspending_subaward`, 68 `idrc_iati`, 51 `gates_foundation`, plus 36 other sources), which explains the rich award metadata (`amount_usd` present on 86.0%, with `amount_usd_basis` split across 290 `usd_native`, 211 `daily_rate`, 2 `annual_average`, and 82 missing), but only **19.0%** link to any paper, and `recipient_countries` is filled on only **24.3%**.

---

### 4. Seed HRCS crosswalk & data-quality issue log
- **Top 30 topics → UK HRCS Health Categories:** Draft mappings for the 30 most common Ghana health topics are in [`outputs/D_top30_topics_for_hrcs_coding.csv`](outputs/D_top30_topics_for_hrcs_coding.csv) (marked `AI-drafted; pending manual review`, with secondary categories flagged for multi-category topics such as cardiometabolic disease and maternal/child health).
- **Data-quality issue log:** Seven documented OpenAlex data-quality issues (missing national funders, 0%-filled domestic awards, 19% output linkage, 24.3% `recipient_countries` fill rate, funder disambiguation/hierarchy fragmentation, schema/live-index drift, and a case study of a funder named in a paper but invisible in OpenAlex) are logged in [`ISSUES.md`](ISSUES.md).

---

## Reproducing the analysis

Requires Python 3.10+ and `requests`, `pandas`, and `matplotlib`:

```powershell
pip install requests pandas matplotlib
```

Save your OpenAlex API key (from https://openalex.org/settings/api-key) in a local `.env` file in the project root (ignored by `.gitignore`; never commit keys):

```text
OPENALEX_API_KEY=your-key-here
OPENALEX_EMAIL=your-email@example.com
```

Run the scripts in order:

```powershell
python 01_probe_schema.py > probe_output.txt   # Step 1: verify key, schema, and filter names (~10 calls)
python 02_ghana_landscape.py                   # Step 2: main analysis + 3 figures (~137 calls, ~US$0.014)
python 03_sensitivity_checks.py                # Step 3: fixed award audit, author-cap sensitivity, Ghana/Global coverage comparison (~115 calls, ~US$0.012)
python 04_air_climate_ghana.py                 # Step 4: Air Pollution & Climate-Health landscape + map JSON (~25 calls, ~US$0.003)
python 04a_funder_aliases.py                   # Step 4a: funder acronyms/alternate names for the dashboard search (~64 calls)
python 05_build_map.py                         # Step 5: rebuild self-contained interactive map (docs/index.html)
```

> **Note on live-API reproducibility:** During the first (2015–2024) run, the same filter run two hours apart shifted the corpus by 152 works (`17,801` → `17,649`, with `authors_count:0 == 0`), reflecting OpenAlex's rolling index updates. Percentages were unchanged (40.0% funded; 84%–91% foreign). The full global project will run on a pinned OpenAlex Parquet snapshot in DuckDB for exact reproducibility.

---

## Repository structure

| File | Purpose |
| --- | --- |
| `oa.py` | Minimal OpenAlex API client (`.env` loader, retries, cursor paging, cost tally) |
| `common.py` | Shared helpers: domestic/foreign/unknown funder classification, `NA`-safe CSV reading, field-completeness check |
| `01_probe_schema.py` | Step 1: live API schema and filter verification |
| `02_ghana_landscape.py` | Step 2: coverage, funder origin, top 15 funders, top 30 topics, award completeness, and 3 figures |
| `03_sensitivity_checks.py` | Step 3: extended award audit, `authors_count` sensitivity (`≤20`, `≤10`), and Ghana vs. Global coverage comparison (also computes Kenya, kept in the CSV but no longer reported) |
| `04_air_climate_ghana.py` | Step 4: Ghana Air Pollution & Climate-Health analysis (9 Domain-3 topics) + `outputs/map_data.json` export |
| `04a_funder_aliases.py` | Step 4a: fetches OpenAlex alternate names (e.g. NIH, NIEHS, USAID) so the dashboard funder search works with acronyms |
| `04b_enrich_papers_for_map.py` | Step 4b: fetches clickable OpenAlex paper links (`https://openalex.org/W...`) & OA full-text URLs into `outputs/map_data.json` |
| `05_build_map.py` | Step 5: builds self-contained GitHub Pages interactive map (`docs/index.html`) |
| `docs/index.html` | Interactive world funding-flow map + evidence dashboard (deploy directly via GitHub Pages `/docs`) |
| `ISSUES.md` | Structured OpenAlex data-quality issue log ready for GitHub Issues |
| `LINKEDIN_POSTS.md` | Ready-to-publish LinkedIn posts covering the main pilot, Air Pollution & Climate Health, and data-quality traps |
| `outputs/A_funding_coverage_by_year.csv` | Works naming ≥1 funder by year (2015–2026) |
| `outputs/B_*` | Funder metadata, annual funder–work links, and domestic vs. foreign shares |
| `outputs/C_top15_funders.csv` | Top 15 funders linked to Ghana-affiliated health works |
| `outputs/D_top30_topics_for_hrcs_coding.csv` | Top 30 topics with draft HRCS Health Category mappings for manual review |
| `outputs/E_award_record_completeness*.csv` | Corrected award-record completeness (basic and extended with `amount_usd` & `recipient_countries`) |
| `outputs/F_author_cap_sensitivity.csv` | Full set vs. `≤20` and `≤10` authors sensitivity comparison |
| `outputs/G_metadata_lag_comparison.csv` | Ghana vs. Global Health Sciences funding coverage, 2015–2026 (Kenya columns retained but not reported) |
| `outputs/fig1–fig3_*.png` | Publication-ready pilot figures |
