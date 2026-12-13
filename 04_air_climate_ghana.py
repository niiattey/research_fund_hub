"""
04_air_climate_ghana.py - Air Pollution & Climate-Health funding landscape in Ghana (common.YEARS)
plus unified JSON export for the interactive GitHub Pages map (docs/index.html).

Uses 9 verified OpenAlex topics covering Air Pollution & Climate-Health in Ghana:
  T10190  Air Quality and Health Impacts
  T11244  Climate Change and Health Impacts
  T12120  Air Quality Monitoring and Forecasting
  T10075  Atmospheric chemistry and aerosols
  T11002  Indoor Air Quality and Microbial Exposure
  T14169  Public Health and Environmental Issues
  T13148  Environmental and Air Quality Management
  T12916  COVID-19 impact on air quality
  T13530  Climate Change and Environmental Impact

Note: Every one of these 9 topics sits in OpenAlex Domain 3 (Physical Sciences),
so a naive Health Sciences (Domain 4) filter misses 100% of them.
"""

import json
from datetime import date
from pathlib import Path
import pandas as pd
import oa
from common import SUPRANATIONAL_CODES, YEAR_SPAN, YEARS, origin_of, read_csv, short_aliases

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)
COUNTRY = "GH"

AIR_CLIMATE_TOPICS = {
    "T10190": "Air Quality and Health Impacts",
    "T11244": "Climate Change and Health Impacts",
    "T12120": "Air Quality Monitoring and Forecasting",
    "T10075": "Atmospheric chemistry and aerosols",
    "T11002": "Indoor Air Quality and Microbial Exposure",
    "T14169": "Public Health and Environmental Issues",
    "T13148": "Environmental and Air Quality Management",
    "T12916": "COVID-19 impact on air quality",
    "T13530": "Climate Change and Environmental Impact",
}
TOPIC_EXPR = "|".join(AIR_CLIMATE_TOPICS.keys())


def air_filter(year=None, extra=None) -> str:
    yr = str(year) if year else f"{min(YEARS)}-{max(YEARS)}"
    parts = [
        f"authorships.institutions.country_code:{COUNTRY}",
        f"primary_topic.id:{TOPIC_EXPR}",
        f"publication_year:{yr}",
    ]
    if extra:
        parts.append(extra)
    return ",".join(parts)


# Reuse already-known funder countries from B_funders.csv
funder_country: dict[str, str | None] = {}
b_funders_path = OUT / "B_funders.csv"
if b_funders_path.exists():
    bf = read_csv(b_funders_path)
    for _, r in bf.iterrows():
        funder_country[r["funder_id"]] = None if pd.isna(r["country_code"]) else str(r["country_code"])


def ensure_funder_countries(fids: list[str]) -> None:
    missing = [fid for fid in sorted(set(fids)) if fid not in funder_country]
    for i in range(0, len(missing), 50):
        batch = missing[i:i + 50]
        d = oa.get(
            "funders",
            {"filter": f"openalex:{'|'.join(batch)}", "per_page": 100, "select": "id,country_code"},
        )
        for rec in d["results"]:
            funder_country[oa.short_id(rec["id"])] = rec.get("country_code")


print("1. Counting Ghana Air Pollution & Climate-Health works & funders by year ...")
cov_rows, link_rows = [], []
for yr in YEARS:
    total = oa.count("works", air_filter(yr))
    groups = list(oa.paginate("works", {"filter": air_filter(yr), "group_by": "funders.id:include_unknown"}))
    no_funder = sum(g["count"] for g in groups if g["key"] == "unknown")
    cov_rows.append({
        "year": yr,
        "total_works": total,
        "works_no_funder": no_funder,
        "works_with_funder": total - no_funder,
        "pct_with_funder": round(100 * (total - no_funder) / total, 1) if total else 0.0,
    })
    for g in groups:
        if g["key"] != "unknown":
            link_rows.append({
                "year": yr,
                "funder_id": oa.short_id(g["key"]),
                "funder_name": g["key_display_name"],
                "n_works": g["count"],
            })

air_cov = pd.DataFrame(cov_rows)
air_cov.to_csv(OUT / "H_air_climate_coverage_by_year.csv", index=False)

air_links = pd.DataFrame(link_rows)
ensure_funder_countries(air_links["funder_id"].tolist())
air_links["country_code"] = air_links["funder_id"].map(funder_country)
air_links["origin"] = air_links["country_code"].map(origin_of)
air_links.to_csv(OUT / "H_air_climate_funder_links.csv", index=False)

air_top = (
    air_links.groupby(["funder_id", "funder_name", "country_code", "origin"], dropna=False)["n_works"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)
air_top.to_csv(OUT / "H_air_climate_top15_funders.csv", index=False)

# Author-cap sensitivity (<=20 authors) for Air & Climate
print("2. Author-cap sensitivity (<=20 authors) for Air & Climate ...")
total_all = int(air_cov["total_works"].sum())
funded_all = int(air_cov["works_with_funder"].sum())
total_le20 = oa.count("works", air_filter(extra="authors_count:<21"))
g_le20 = list(oa.paginate("works", {"filter": air_filter(extra="authors_count:<21"), "group_by": "funders.id:include_unknown"}))
no_funder_le20 = sum(g["count"] for g in g_le20 if g["key"] == "unknown")
funded_le20 = total_le20 - no_funder_le20
ensure_funder_countries([oa.short_id(g["key"]) for g in g_le20 if g["key"] != "unknown"])
le20_origin = {"Domestic (Ghana)": 0, "Foreign": 0, "Country unknown": 0}
for g in g_le20:
    if g["key"] == "unknown":
        continue
    cc = funder_country.get(oa.short_id(g["key"]))
    orig = origin_of(cc)
    le20_origin[orig] += g["count"]
le20_links_total = sum(le20_origin.values())

# Also check core 2-topic strict health set (T10190 + T11244)
core2_total = oa.count("works", f"authorships.institutions.country_code:{COUNTRY},primary_topic.id:T10190|T11244,publication_year:{YEAR_SPAN}")
core2_any = oa.count("works", f"authorships.institutions.country_code:{COUNTRY},topics.id:T10190|T11244,publication_year:{YEAR_SPAN}")

print(f"\n=== AIR POLLUTION & CLIMATE-HEALTH SUMMARY (GHANA, {YEAR_SPAN}) ===")
print(f"9-topic corpus (primary_topic): {total_all} works | {funded_all} funded ({100*funded_all/total_all:.1f}%)")
print(f"Strict 2-topic core (T10190|T11244): primary_topic={core2_total} works | any topic={core2_any} works")
print(f"<=20 authors: {total_le20} works | {funded_le20} funded ({100*funded_le20/total_le20:.1f}%) | Foreign share={100*le20_origin['Foreign']/le20_links_total:.1f}% | Domestic={100*le20_origin['Domestic (Ghana)']/le20_links_total:.1f}%")
print("\nBy year:")
print(air_cov.to_string(index=False))
orig_tot = air_links.groupby("origin")["n_works"].sum()
print("\nOrigin share (all 9-topic links):")
for k, v in orig_tot.items():
    print(f"  {k}: {v} ({100*v/orig_tot.sum():.1f}%)")
print("\nTop 15 funders (Air Pollution & Climate-Health):")
print(air_top.to_string(index=False))


# ============================================================================
# 3. BUILD UNIFIED MAP JSON FOR docs/index.html
# ============================================================================
print("\n3. Building outputs/map_data.json ...")


def build_country_payload(links_df: pd.DataFrame) -> dict:
    by_country = {}
    for cc, grp in links_df.groupby("country_code", dropna=False):
        key = "EU_UNKNOWN" if (pd.isna(cc) or not str(cc).strip()) else str(cc).strip()
        by_year = {str(int(y)): int(v) for y, v in grp.groupby("year")["n_works"].sum().items()}
        top_f = [
            {"id": fid, "name": name, "links": int(n)}
            for (fid, name), n in grp.groupby(["funder_id", "funder_name"])["n_works"]
            .sum()
            .sort_values(ascending=False)
            .head(8)
            .items()
        ]
        by_country[key] = {
            "total_links": int(grp["n_works"].sum()),
            "distinct_funders": int(grp["funder_id"].nunique()),
            "by_year": by_year,
            "top_funders": top_f,
        }
    return by_country


health_cov = read_csv(OUT / "A_funding_coverage_by_year.csv")
health_links = read_csv(OUT / "B_funder_work_links_by_year.csv")
health_links["origin"] = health_links["country_code"].map(origin_of)   # same rule as the air set
lag_df = read_csv(OUT / "G_metadata_lag_comparison.csv")
sens_df = read_csv(OUT / "F_author_cap_sensitivity.csv")
hrcs_df = read_csv(OUT / "D_top30_topics_for_hrcs_coding.csv")

def n_countries(codes: pd.Series) -> int:
    """Distinct real funder countries (excludes missing codes and supranational 'EU')."""
    return int(codes.dropna().loc[lambda s: ~s.isin(SUPRANATIONAL_CODES)].nunique())


# Alternate names/acronyms from 04a_funder_aliases.py (optional; search falls back to names only)
_alias_path = OUT / "B_funder_alternate_titles.csv"
FUNDER_ALIASES = (
    {r["funder_id"]: r["alternate_titles"] for _, r in read_csv(_alias_path).iterrows()
     if isinstance(r["alternate_titles"], str)}
    if _alias_path.exists() else {}
)


def build_funder_list(links_df: pd.DataFrame) -> list[dict]:
    """Every funder in the dataset (for the dashboard's funder search), most links first."""
    out = []
    for (fid, name), grp in links_df.groupby(["funder_id", "funder_name"]):
        cc = grp["country_code"].iloc[0]
        out.append({
            "id": fid,
            "name": name,
            "cc": None if pd.isna(cc) or not str(cc).strip() else str(cc).strip(),
            "links": int(grp["n_works"].sum()),
            "by_year": {str(int(y)): int(v) for y, v in grp.groupby("year")["n_works"].sum().items()},
            "aka": short_aliases(FUNDER_ALIASES.get(fid, "")),
        })
    return sorted(out, key=lambda f: -f["links"])


# Summarize origin totals for both datasets
def origin_summary(df: pd.DataFrame) -> dict:
    tot = int(df["n_works"].sum())
    by_o = df.groupby("origin")["n_works"].sum().to_dict()
    return {
        "total_links": tot,
        "domestic_links": int(by_o.get("Domestic (Ghana)", 0)),
        "foreign_links": int(by_o.get("Foreign", 0)),
        "unknown_links": int(by_o.get("Country unknown", 0)),
        "pct_domestic": round(100 * by_o.get("Domestic (Ghana)", 0) / tot, 1) if tot else 0.0,
        "pct_foreign": round(100 * by_o.get("Foreign", 0) / tot, 1) if tot else 0.0,
        "pct_unknown": round(100 * by_o.get("Country unknown", 0) / tot, 1) if tot else 0.0,
    }


map_data = {
    "generated_date": date.today().isoformat(),
    "years": YEARS,
    "datasets": {
        "health": {
            "label": "All Ghana Health Sciences",
            "subtitle": f"OpenAlex Domain 4 (Health Sciences), Ghana-affiliated works, {YEARS[0]}–{YEARS[-1]}",
            "total_works": int(health_cov["total_works"].sum()),
            "works_with_funder": int(health_cov["works_with_funder"].sum()),
            "pct_with_funder": round(100 * health_cov["works_with_funder"].sum() / health_cov["total_works"].sum(), 1),
            "distinct_countries": n_countries(health_links["country_code"]),
            "origin": origin_summary(health_links),
            "coverage_by_year": [
                {
                    "year": int(r["year"]),
                    "total": int(r["total_works"]),
                    "funded": int(r["works_with_funder"]),
                    "pct": round(float(r["pct_with_funder"]), 1),
                }
                for _, r in health_cov.iterrows()
            ],
            "countries": build_country_payload(health_links),
            "funders": build_funder_list(health_links),
        },
        "air_climate": {
            "label": "Air Pollution & Climate Health",
            "subtitle": f"9 OpenAlex Air Quality & Climate-Health topics (all Domain 3: Physical Sciences), Ghana, {YEARS[0]}–{YEARS[-1]}",
            "total_works": total_all,
            "works_with_funder": funded_all,
            "pct_with_funder": round(100 * funded_all / total_all, 1) if total_all else 0.0,
            "distinct_countries": n_countries(air_links["country_code"]),
            "core_2topic_primary": core2_total,
            "core_2topic_any": core2_any,
            "le20_summary": {
                "total_works": total_le20,
                "works_with_funder": funded_le20,
                "pct_with_funder": round(100 * funded_le20 / total_le20, 1) if total_le20 else 0.0,
                "pct_foreign": round(100 * le20_origin["Foreign"] / le20_links_total, 1) if le20_links_total else 0.0,
                "pct_domestic": round(100 * le20_origin["Domestic (Ghana)"] / le20_links_total, 1) if le20_links_total else 0.0,
            },
            "topics": [{"id": k, "name": v} for k, v in AIR_CLIMATE_TOPICS.items()],
            "origin": origin_summary(air_links),
            "coverage_by_year": [
                {
                    "year": int(r["year"]),
                    "total": int(r["total_works"]),
                    "funded": int(r["works_with_funder"]),
                    "pct": round(float(r["pct_with_funder"]), 1),
                }
                for _, r in air_cov.iterrows()
            ],
            "countries": build_country_payload(air_links),
            "funders": build_funder_list(air_links),
        },
    },
    "benchmarks": {
        "lag": lag_df.to_dict(orient="records"),
        "author_cap": sens_df.to_dict(orient="records"),
        "hrcs_top": hrcs_df.groupby("hrcs_health_category")["n_works"].sum().sort_values(ascending=False).reset_index().to_dict(orient="records"),
    },
}

(OUT / "map_data.json").write_text(json.dumps(map_data, indent=2), encoding="utf-8")
print("Saved outputs/map_data.json")
print("\n" + oa.cost_summary())
