# How visible is Ghana's health research funding in OpenAlex?

Proof of concept for the OpenAlex health research funding landscape proposal (*"Who funds health research, on what, and where?"*). It evaluates funding metadata coverage, domestic versus foreign funder shares, author-count sensitivity, award-record completeness, seed HRCS topic coding, and an **Air Pollution & Climate-Health** deep dive for **Ghana-affiliated works published in 2015–2024** using the live OpenAlex API.

- **Live Interactive Map:** [https://niiattey.github.io/research_fund_hub/](https://niiattey.github.io/research_fund_hub/) (source: [`docs/index.html`](docs/index.html)) — switch between **All Ghana Health Sciences (108 funder countries)** and **Air Pollution & Climate Health**, scrub 2015–2024, click any country to inspect its top OpenAlex funders, and click straight through to read papers on OpenAlex.
- **GitHub Repository:** [https://github.com/niiattey/research_fund_hub](https://github.com/niiattey/research_fund_hub)
- **Data-Quality Issue Log:** [`ISSUES.md`](ISSUES.md)
- **LinkedIn Showcase Drafts:** [`LINKEDIN_POSTS.md`](LINKEDIN_POSTS.md)

---

## Key findings

### 1. Funding metadata coverage — and why the 2015–2024 share drop needs caution
Across **17,801** Ghana-affiliated Health Sciences works (2015–2024; 17,649 after a same-day OpenAlex live-index refresh), **39.9%–40.0%** (~7,098 works) name at least one funder in OpenAlex.

![Funding metadata coverage, Ghana-affiliated health research](outputs/fig1_funding_coverage.png)

- **Absolute funded output more than doubled:** works naming ≥1 funder rose from **430** (2015) to **974** (2024).
- **Share with a named funder fell from 45.3% (2015) to 34.6% (2024)** because works with no recorded funder grew faster (520 → 1,842).
- **Kenya and Global comparison (metadata lag check):** To test whether the declining share is simply an OpenAlex extraction lag, we ran the identical query for **Kenya (`KE`)** and all **Global Health Sciences** works (`outputs/G_metadata_lag_comparison.csv`):

| Year | Ghana works | Ghana % funded | Kenya works | Kenya % funded | Global Health % funded |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2015 | 950 | 45.3% | 1,521 | 49.0% | 15.1% |
| 2018 | 1,267 | 45.5% | 1,978 | 49.2% | 17.7% |
| 2021 | 2,161 | 41.0% | 2,606 | 53.4% | 22.7% |
| 2022 | 2,481 | 38.3% | 2,661 | 52.9% | 23.9% |
| 2023 | 2,514 | 34.9% | 2,785 | 49.9% | 22.6% |
| 2024 | 2,816 | 34.6% | 3,169 | 43.6% | 22.3% |

Two patterns stand out, and the cause remains open pending journal, article-type, and topic stratification:
1. **2023–2024 tail dip is partly metadata lag:** Kenya dropped 9.3 percentage points between 2022 and 2024 (52.9% → 43.6%), and global coverage edged down slightly (23.9% → 22.3%).
2. **2018–2022 divergence is Ghana-specific:** Ghana's funded share slid from **45.5% to 38.3%** while both Kenya (49.2% → 52.9%) and Global Health Sciences (17.7% → 23.9%) rose.

---

### 2. Domestic vs. foreign funders & large-collaboration sensitivity
In the full dataset, funders based abroad account for **86.0% to 92.7%** of funder–work links each year (91.0% pooled), domestic Ghanaian funders account for **5.4% to 10.8%** (6.9% pooled), and supranational/unknown-country funders (mostly European Commission / Horizon / FP7 programmes with `country_code: null`) account for **1.6% to 3.2%**.

![Where the named funders are based](outputs/fig2_domestic_vs_foreign.png)

Because "Ghana-affiliated" includes mega-consortium papers with hundreds of authors (e.g., Global Burden of Disease / AMR collaborations), we tested sensitivity to capping `authors_count` (`outputs/F_author_cap_sensitivity.csv`):

| Slice (Ghana Health, 2015–2024) | Works | With funder (%) | Funder links | Domestic | Foreign | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Full set (all authors) | 17,649 | 40.0% | 26,860 | 6.9% | **91.0%** | 2.1% |
| ≤20 authors | 16,799 | 37.8% | 16,013 | 10.9% | **86.6%** | 2.5% |
| ≤10 authors | 14,438 | 33.1% | 10,466 | 13.9% | **84.0%** | 2.0% |

- Papers with **>20 authors** are only **4.8%** of works (~850 papers) yet generate **40.4%** of all funder–work links.
- Removing them doubles the domestic share (6.9% → 13.9% at ≤10 authors) and puts **University of Ghana** at #1 ahead of NIH — yet **foreign funders still hold 84% to 87% of links**.

![Top 15 funders of Ghana-affiliated health research](outputs/fig3_top_funders.png)

> **Important distinction on "domestic funders":** OpenAlex lists only **16** Ghanaian funders (`country_code: GH`), and **97.3%** (1,824 / 1,875) of domestic health funder links come from **universities and university institutes** (University of Ghana, KNUST, Noguchi Memorial Institute, UHAS, UCC) — institutional support rather than national health research grantmakers. No dedicated Ghanaian national health research funder appears in OpenAlex, illustrating why the main framework explicitly types funders.

---

### 3. Award record completeness (`/awards` endpoint)
Checking real non-empty values (treating empty lists `[]` and all-null dicts as missing; `outputs/E_award_record_completeness_extended.csv`):

| Award set | n | Amount | `amount_usd` | Start year | Lead PI | Institution | `recipient_countries` | Linked to outputs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Awards from Ghanaian funders | 215 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 94.9% *(built-in)* |
| Awards held by Ghanaian institutions | 585 | 86.2% | 86.0% | 99.3% | 99.8% | 100.0% *(by filter)* | 24.3% | 19.0% |

- **Ghanaian-funder awards (n = 215):** Every core metadata field is **0% populated** (`institution_awarded` is stored as `[]`). The 94.9% output linkage is built in because these stub awards come from paper acknowledgments.
- **Awards held by Ghanaian institutions (n = 585):** Rich award metadata (`amount_usd` present on 86.0%, with `amount_usd_basis` split across 290 `usd_native`, 211 `daily_rate`, 2 `annual_average`, and 82 missing), but only **19.0%** link to any paper, and `recipient_countries` is filled on only **24.3%**.

---

### 4. Seed HRCS crosswalk & data-quality issue log
- **Top 30 topics → UK HRCS Health Categories:** Draft mappings for the 30 most common Ghana health topics are in [`outputs/D_top30_topics_for_hrcs_coding.csv`](outputs/D_top30_topics_for_hrcs_coding.csv) (marked `AI-drafted; pending manual review`, with secondary categories flagged for multi-category topics such as cardiometabolic disease and maternal/child health).
- **Data-quality issue log:** Six documented OpenAlex data-quality issues (missing national funders, 0%-filled domestic awards, 19% output linkage, 24.3% `recipient_countries` fill rate, funder disambiguation/hierarchy fragmentation, and schema/live-index drift) are logged in [`ISSUES.md`](ISSUES.md).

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
python 03_sensitivity_checks.py                # Step 3: fixed award audit, author-cap sensitivity, Kenya/Global lag (~102 calls, ~US$0.010)
python 04_air_climate_ghana.py                 # Step 4: Air Pollution & Climate-Health landscape + map JSON (~25 calls, ~US$0.003)
python 05_build_map.py                         # Step 5: rebuild self-contained interactive map (docs/index.html)
```

> **Note on live-API reproducibility:** Running the same 2015–2024 filter two hours apart shifted the corpus by 152 works (`17,801` → `17,649`, with `authors_count:0 == 0`), reflecting OpenAlex's rolling index updates. Percentages were unchanged (40.0% funded; 84%–91% foreign). The full global project will run on a pinned OpenAlex Parquet snapshot in DuckDB for exact reproducibility.

---

## Repository structure

| File | Purpose |
| --- | --- |
| `oa.py` | Minimal OpenAlex API client (`.env` loader, retries, cursor paging, cost tally) |
| `01_probe_schema.py` | Step 1: live API schema and filter verification |
| `02_ghana_landscape.py` | Step 2: coverage, funder origin, top 15 funders, top 30 topics, award completeness, and 3 figures |
| `03_sensitivity_checks.py` | Step 3: extended award audit, `authors_count` sensitivity (`≤20`, `≤10`), and Ghana/Kenya/Global lag check |
| `04_air_climate_ghana.py` | Step 4: Ghana Air Pollution & Climate-Health analysis (9 Domain-3 topics) + `outputs/map_data.json` export |
| `04b_enrich_papers_for_map.py` | Step 4b: fetches clickable OpenAlex paper links (`https://openalex.org/W...`) & OA full-text URLs into `outputs/map_data.json` |
| `05_build_map.py` | Step 5: builds self-contained GitHub Pages interactive map (`docs/index.html`) |
| `docs/index.html` | Interactive world funding-flow map + evidence dashboard (deploy directly via GitHub Pages `/docs`) |
| `ISSUES.md` | Structured OpenAlex data-quality issue log ready for GitHub Issues |
| `LINKEDIN_POSTS.md` | Ready-to-publish LinkedIn posts covering the main pilot, Air Pollution & Climate Health, and data-quality traps |
| `outputs/A_funding_coverage_by_year.csv` | Works naming ≥1 funder by year (2015–2024) |
| `outputs/B_*` | Funder metadata, annual funder–work links, and domestic vs. foreign shares |
| `outputs/C_top15_funders.csv` | Top 15 funders linked to Ghana-affiliated health works |
| `outputs/D_top30_topics_for_hrcs_coding.csv` | Top 30 topics with draft HRCS Health Category mappings for manual review |
| `outputs/E_award_record_completeness*.csv` | Corrected award-record completeness (basic and extended with `amount_usd` & `recipient_countries`) |
| `outputs/F_author_cap_sensitivity.csv` | Full set vs. `≤20` and `≤10` authors sensitivity comparison |
| `outputs/G_metadata_lag_comparison.csv` | Ghana vs. Kenya vs. Global Health Sciences funding coverage (2015–2024) |
| `outputs/fig1–fig3_*.png` | Publication-ready pilot figures |
