"""
04b_enrich_papers_for_map.py - Enriches outputs/map_data.json with direct clickable
OpenAlex paper records (https://openalex.org/W...) for:
  - Top Ghana Health Sciences papers (<=20 authors & overall) + per-country samples
  - Top Ghana Air Pollution & Climate-Health papers + per-country samples
  - Refreshes the HRCS category totals from outputs/D_top30_topics_for_hrcs_coding.csv
"""

import json
from pathlib import Path
import pandas as pd
import oa
from common import RECENT_SPAN, YEAR_SPAN

OUT = Path("outputs")
MAP_JSON = OUT / "map_data.json"
data = json.loads(MAP_JSON.read_text(encoding="utf-8"))

AIR_TOPICS = "|".join(t["id"] for t in data["datasets"]["air_climate"]["topics"])
HEALTH_BASE = f"authorships.institutions.country_code:GH,primary_topic.domain.id:4,publication_year:{YEAR_SPAN}"
AIR_BASE = f"authorships.institutions.country_code:GH,primary_topic.id:{AIR_TOPICS},publication_year:{YEAR_SPAN}"
SELECT_WORKS = "id,display_name,publication_year,cited_by_count,doi,open_access,primary_topic,funders"


def simplify_work(w: dict) -> dict:
    oa_info = w.get("open_access") or {}
    pt = w.get("primary_topic") or {}
    funders = [f.get("display_name") for f in (w.get("funders") or []) if f.get("display_name")]
    return {
        "id": oa.short_id(w["id"]),
        "openalex_url": w["id"],
        "title": w.get("display_name") or "(Untitled)",
        "year": w.get("publication_year"),
        "citations": w.get("cited_by_count") or 0,
        "doi": w.get("doi"),
        "oa_url": oa_info.get("oa_url"),
        "is_oa": bool(oa_info.get("is_oa")),
        "topic": pt.get("display_name") or "",
        "funders": funders[:4],
    }


def fetch_works(filter_str: str, per_page: int = 20, sort: str = "cited_by_count:desc") -> list[dict]:
    d = oa.get(
        "works",
        {"filter": filter_str, "per_page": per_page, "sort": sort, "select": SELECT_WORKS},
    )
    return [simplify_work(w) for w in d.get("results", [])]


print("1. Fetching featured Ghana Health Sciences papers (<=20 authors, funded) ...")
health_featured_cited = fetch_works(f"{HEALTH_BASE},authors_count:<21,funders.id:!null", per_page=20, sort="cited_by_count:desc")
health_featured_recent = fetch_works(f"{HEALTH_BASE},authors_count:<21,funders.id:!null,publication_year:{RECENT_SPAN}", per_page=15, sort="cited_by_count:desc")
seen = set()
health_papers = []
for w in health_featured_cited + health_featured_recent:
    if w["id"] not in seen:
        seen.add(w["id"])
        health_papers.append(w)

print("2. Fetching featured Ghana Air Pollution & Climate-Health papers ...")
air_cited = fetch_works(AIR_BASE, per_page=25, sort="cited_by_count:desc")
air_recent = fetch_works(f"{AIR_BASE},publication_year:{RECENT_SPAN}", per_page=15, sort="cited_by_count:desc")
seen_air = set()
air_papers = []
for w in air_cited + air_recent:
    if w["id"] not in seen_air:
        seen_air.add(w["id"])
        air_papers.append(w)

print("3. Fetching top 4 sample papers per top funder country (Health) ...")
top_health_countries = [
    k for k, _ in sorted(
        data["datasets"]["health"]["countries"].items(),
        key=lambda kv: -kv[1]["total_links"],
    )
    if k not in ("EU_UNKNOWN", "EU")
][:15]

for cc in top_health_countries:
    fids = [f["id"] for f in data["datasets"]["health"]["countries"][cc]["top_funders"][:5]]
    if fids:
        papers = fetch_works(f"{HEALTH_BASE},authors_count:<21,funders.id:{'|'.join(fids)}", per_page=4, sort="cited_by_count:desc")
        data["datasets"]["health"]["countries"][cc]["sample_papers"] = papers

# Also EU_UNKNOWN sample papers via its top funder IDs
eu_fids = [f["id"] for f in data["datasets"]["health"]["countries"].get("EU_UNKNOWN", {}).get("top_funders", [])[:5]]
if eu_fids:
    data["datasets"]["health"]["countries"]["EU_UNKNOWN"]["sample_papers"] = fetch_works(
        f"{HEALTH_BASE},authors_count:<21,funders.id:{'|'.join(eu_fids)}", per_page=4, sort="cited_by_count:desc"
    )

print("4. Fetching top 4 sample papers per top funder country (Air Pollution & Climate) ...")
top_air_countries = [
    k for k, _ in sorted(
        data["datasets"]["air_climate"]["countries"].items(),
        key=lambda kv: -kv[1]["total_links"],
    )
    if k not in ("EU_UNKNOWN", "EU")
][:10]

for cc in top_air_countries:
    fids = [f["id"] for f in data["datasets"]["air_climate"]["countries"][cc]["top_funders"][:5]]
    if fids:
        papers = fetch_works(f"{AIR_BASE},funders.id:{'|'.join(fids)}", per_page=4, sort="cited_by_count:desc")
        data["datasets"]["air_climate"]["countries"][cc]["sample_papers"] = papers

data["datasets"]["health"]["featured_papers"] = health_papers
data["datasets"]["health"]["openalex_base_filter"] = HEALTH_BASE
data["datasets"]["air_climate"]["featured_papers"] = air_papers
data["datasets"]["air_climate"]["openalex_base_filter"] = AIR_BASE

# Refresh HRCS breakdown from updated CSV (now using "Infectious diseases")
hrcs_df = pd.read_csv(OUT / "D_top30_topics_for_hrcs_coding.csv")
data["benchmarks"]["hrcs_top"] = (
    hrcs_df.groupby("hrcs_health_category")["n_works"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
    .to_dict(orient="records")
)

MAP_JSON.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(f"Updated outputs/map_data.json: {len(health_papers)} Health featured papers, {len(air_papers)} Air/Climate featured papers.")
print(oa.cost_summary())
