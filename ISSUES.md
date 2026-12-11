# OpenAlex Data-Quality Issue Log (Ghana Health Research Pilot)

Each issue below was identified while running the 2015–2024 Ghana health research proof of concept against the live OpenAlex API (`api.openalex.org`, December 2026). Issues are structured using the four problem classes proposed for the main project so they can be filed directly as GitHub issues and shared with the OpenAlex team.

---

## Issue 1 — Missing Funders: No dedicated Ghanaian national health research funders in OpenAlex
- **Problem class:** Missing funders
- **Affected endpoint / query:** `/funders?filter=country_code:GH`
- **Observation:** OpenAlex returns only **16 funders** with `country_code: GH`, of which **10** appear on 2015–2024 Ghana-affiliated Health Sciences works (1,875 funder–work links total). Of those 1,875 links, **97.3% (1,824)** come from universities or university-affiliated institutes (University of Ghana, KNUST, Noguchi Memorial Institute, UHAS, UCC) — i.e., institutional support rather than national health research grantmakers. Dedicated national health research bodies (e.g., Ghana Health Service Research & Development Division, Ministry of Health Ghana, National Health Insurance Authority, Ghana National Research Fund) are absent from the Ghanaian funder list.
- **Impact on landscape results:** High. Domestic health research funding in Ghana appears almost exclusively university-based (~7% of links overall; ~11–14% after capping author counts), masking any national public-sector health funding not indexed via Crossref Funder Registry or ROR.
- **Proposed action:** Audit Ghanaian public health agencies and national research bodies against ROR/OpenAlex funder records and propose curated additions/mappings.

---

## Issue 2 — Incomplete Award Metadata: All 215 awards from Ghanaian funders have 0% core metadata
- **Problem class:** Incomplete award metadata
- **Affected endpoint / query:** `/awards?filter=funder.id:F4320323307|F4320327422|...` (all 16 `country_code:GH` funders)
- **Observation:** Across all **215** award records attributed to Ghanaian funders:
  - `amount`: **0.0%** filled
  - `amount_usd`: **0.0%** filled
  - `start_year`: **0.0%** filled
  - `lead_investigator`: **0.0%** filled
  - `institution_awarded`: **0.0%** filled (stored as empty lists `[]`, which naive `notna()` checks miscount as 100% populated)
  - `recipient_countries`: **0.0%** filled
  - `funded_outputs_count > 0`: **94.9%** (by construction, because these stub award records appear to be extracted from paper funding acknowledgments rather than ingested from funder grant registries).
- **Impact on landscape results:** High. Any dollar-based or award-level landscape that filters for complete award metadata drops 100% of Ghanaian-funder awards.
- **Proposed action:** Flag acknowledgement-derived stub awards explicitly in provenance reporting; work with OpenAlex and African institutional repositories to test structured grant-feed ingestion.

---

## Issue 3 — Broken / Sparse Award-to-Output Links: Only 19% of awards held by Ghanaian institutions link to papers
- **Problem class:** Broken award-to-output links
- **Affected endpoint / query:** `/awards?filter=institution_awarded.country_code:GH`
- **Observation:** OpenAlex contains **585** awards held by Ghanaian institutions with relatively high metadata completeness (`amount`: 86.2%, `amount_usd`: 86.0%, `start_year`: 99.3%, `lead_investigator`: 99.8%). However, only **19.0%** (111 of 585) have `funded_outputs_count > 0`.
- **Impact on landscape results:** High. Connecting award dollars to downstream disease-area publications misses >80% of grants held by Ghanaian institutions, creating a disconnect between `/awards`-based and `/works`-based funding views.
- **Proposed action:** Sample unlinked Ghanaian-institution awards (especially NIH, Wellcome, MRC, and EDCTP grants) to determine whether grant ID formatting mismatches or missing Crossref/PubMed grant links explain the 81% gap.

---

## Issue 4 — Incomplete Award Geography: `recipient_countries` populated on only 24.3% of Ghanaian-institution awards
- **Problem class:** Incomplete geography / field consistency
- **Affected endpoint / query:** `/awards?filter=institution_awarded.country_code:GH`
- **Observation:** Although all **585** awards have `institution_awarded.country_code == "GH"`, `recipient_countries` is populated on only **24.3%** (142 of 585).
- **Impact on landscape results:** Medium–High. Analysts filtering `/awards` by `recipient_countries` instead of `institution_awarded.country_code` miss ~76% of grants awarded to Ghanaian institutions.
- **Proposed action:** Derive or backfill `recipient_countries` from `institution_awarded.country_code` where absent, and document the distinction between the two fields.

---

## Issue 5 — Funder Disambiguation & Hierarchy Fragmentation (University of Ghana, EU programmes, NIH institutes)
- **Problem class:** Funder disambiguation
- **Affected endpoint / query:** `/works?group_by=funders.id` and `/funders`
- **Observation:** Three distinct disambiguation/hierarchy patterns affect top-funder rankings and geographic attribution:
  1. **University of Ghana split across 3 funder IDs:** `University of Ghana` (`F4320323307`, 932 works), `Noguchi Memorial Institute for Medical Research, University of Ghana` (`F4320335759`, 272 works), and `University of Ghana Business School` (`F4320335035`, 16 works).
  2. **Supranational EU funding split across 9+ funder IDs, all with `country_code: null`:** `European Commission` (`F4320320300`, 379 works), `H2020 European Research Council` (`F4320338335`, 35), `Horizon 2020 Framework Programme` (`F4320332999`, 32), `Seventh Framework Programme` (`F4320334960`, 18), `European Regional Development Fund` (`F4320335322`, 15), `FP7 Ideas: European Research Council` (`F4320338352`, 13), `European Research Council` (`F4320334678`, 7), `HORIZON EUROPE Framework Programme` (`F4320334322`, 7), and `FP7 International Cooperation` (`F4320338362`, 6). Because `country_code` is `null`, these land in `"Country unknown"` rather than `"Multilateral / Supranational"`.
  3. **Parent/child funder co-listing (NIH):** `National Institutes of Health` (`F4320332161`, 1,025 works) appears alongside its own institutes (`Fogarty International Center` 536, `NIAID` 401, `NICHD` 199), inflating un-deduplicated funder–work link counts.
- **Impact on landscape results:** High. Without parent–child roll-up and multilateral funder typing, foreign/multilateral link shares and top-funder rankings are distorted.
- **Proposed action:** Build a funder hierarchy & Viergever–Hendriks typing crosswalk (Public national/regional, Philanthropic, ODA, Multilateral, Industry, Academic/Institutional) and report deduplicated parent-level totals alongside raw links.

---

## Issue 6 — API Schema & Live Index Drift (`is_global_south` removed from `/funders`; live count shifts)
- **Problem class:** Schema / reproducibility
- **Affected endpoint / query:** `/funders?select=...` and `/works?filter=...`
- **Observation:**
  1. Requesting `is_global_south` in `/funders?select=...` returns `HTTP 400: is_global_south is not a valid select field`.
  2. Identical queries for Ghana-affiliated Health Sciences works (2015–2024) shifted by **152 works** (`17,801` → `17,649`) within two hours on the live API due to rolling index updates/deduplication (confirmed `authors_count:0` is 0; all 10 annual totals shifted slightly).
- **Impact on landscape results:** Low on rounded shares (coverage stayed 40.0%, foreign share stayed 84%–91%), but critical for exact reproducibility.
- **Proposed action:** Pin the full global study to a versioned **OpenAlex Parquet snapshot** processed with DuckDB rather than the live rolling API.
