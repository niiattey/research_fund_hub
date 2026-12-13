"""
02_ghana_landscape.py - STEP 2: how visible is Ghana's health research funding in OpenAlex?

Unit of analysis: works published 2015-2026 (common.YEARS) with at least one Ghana-affiliated
author and a primary topic in the Health Sciences domain.

Questions answered (outputs/ folder):
  A. Funding coverage   - share of works naming at least one funder, by year
  B. Who funds          - funder-work links by funder country (domestic vs foreign)
  C. Top funders        - the 15 funders linked to the most works
  D. Topics             - the 30 most common topics, with a blank HRCS column to code by hand
  E. Award records      - how complete OpenAlex award records are for Ghanaian funders
                          (and for awards held by Ghanaian institutions, if that filter exists)

Run 01_probe_schema.py first and set the CONFIG values below from its output.
Cost: roughly 100-300 API calls, mostly grouped counts (no bulk downloads).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import oa
from common import YEARS, is_filled, origin_of

# ----------------------------------------------------------------------------
# CONFIG - confirm each value against probe_output.txt
# ----------------------------------------------------------------------------
COUNTRY = "GH"
HEALTH_DOMAIN_ID = "4"                 # probe section 2: id of "Health Sciences"
FUNDER_GROUP_FIELD = "funders.id"      # probe section 4
FUNDER_ID_FILTER = "openalex"          # probe section 7: "openalex" or "ids.openalex"
AWARD_INSTITUTION_FILTER = "institution_awarded.country_code"  # probe section 5: [ok], 585 awards
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)


def works_filter(year=None) -> str:
    """Filter string for Ghana-affiliated Health Sciences works (one year or the full span)."""
    years = str(year) if year else f"{min(YEARS)}-{max(YEARS)}"
    return (f"authorships.institutions.country_code:{COUNTRY},"
            f"primary_topic.domain.id:{HEALTH_DOMAIN_ID},"
            f"publication_year:{years}")


# ----------------------------------------------------------------------------
# A. Funding coverage by year + raw funder-work links
# ----------------------------------------------------------------------------
print("A. Counting works and funder links by year ...")
coverage_rows, link_rows = [], []
for year in YEARS:
    total = oa.count("works", works_filter(year))
    groups = list(oa.paginate("works", {"filter": works_filter(year),
                                        "group_by": f"{FUNDER_GROUP_FIELD}:include_unknown"}))
    no_funder = sum(g["count"] for g in groups if g["key"] == "unknown")
    coverage_rows.append({"year": year, "total_works": total,
                          "works_no_funder": no_funder,
                          "works_with_funder": total - no_funder})
    for g in groups:
        if g["key"] != "unknown":
            link_rows.append({"year": year, "funder_id": oa.short_id(g["key"]),
                              "funder_name": g["key_display_name"], "n_works": g["count"]})
    print(f"  {year}: {total} works, {total - no_funder} with a funder, "
          f"{sum(g['key'] != 'unknown' for g in groups)} distinct funders")

coverage = pd.DataFrame(coverage_rows)
coverage["pct_with_funder"] = 100 * coverage["works_with_funder"] / coverage["total_works"]
coverage.to_csv(OUT / "A_funding_coverage_by_year.csv", index=False)

links = pd.DataFrame(link_rows)  # one row per funder x year; a work with 3 funders appears 3 times


# ----------------------------------------------------------------------------
# B. Funder metadata (country) for every funder found above
# ----------------------------------------------------------------------------
print("B. Looking up country for each funder ...")
FUNDER_FIELDS = "id,display_name,country_code,works_count,awards_count"


def fetch_funders(ids: list[str]) -> list[dict]:
    """Fetch funder records 50 at a time with an OR filter; fall back to one-by-one."""
    records = []
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        try:
            d = oa.get("funders", {"filter": f"{FUNDER_ID_FILTER}:{'|'.join(batch)}",
                                   "per_page": 100, "select": FUNDER_FIELDS})
            records += d["results"]
        except oa.OpenAlexError:
            for fid in batch:
                try:
                    records.append(oa.get(f"funders/{fid}", {"select": FUNDER_FIELDS}))
                except oa.OpenAlexError as err:
                    print(f"  could not fetch {fid}: {err}")
    return records


funders = pd.DataFrame(fetch_funders(sorted(links["funder_id"].unique())))
funders["funder_id"] = funders["id"].map(oa.short_id)
funders = funders.drop(columns="id")
funders.to_csv(OUT / "B_funders.csv", index=False)

links = links.merge(funders[["funder_id", "country_code"]], on="funder_id", how="left")
links["origin"] = links["country_code"].map(origin_of)
links.to_csv(OUT / "B_funder_work_links_by_year.csv", index=False)

origin_share = (links.groupby(["year", "origin"])["n_works"].sum()
                .unstack(fill_value=0))
origin_share = origin_share.div(origin_share.sum(axis=1), axis=0) * 100
origin_share.round(1).to_csv(OUT / "B_origin_share_by_year.csv")


# ----------------------------------------------------------------------------
# C. Top 15 funders across the whole period
# ----------------------------------------------------------------------------
top = (links.groupby(["funder_id", "funder_name", "origin"])["n_works"].sum()
       .sort_values(ascending=False).head(15).reset_index())
top.to_csv(OUT / "C_top15_funders.csv", index=False)


# ----------------------------------------------------------------------------
# D. Top 30 topics, with an empty column for hand-coding to HRCS
# ----------------------------------------------------------------------------
print("D. Counting topics ...")
topics = pd.DataFrame([{"topic_id": oa.short_id(g["key"]), "topic": g["key_display_name"],
                        "n_works": g["count"]}
                       for g in oa.paginate("works", {"filter": works_filter(),
                                                      "group_by": "primary_topic.id"})])
topics = topics.sort_values("n_works", ascending=False).head(30)
# Keep any HRCS coding already done by hand: merge it back in by topic_id instead of
# overwriting the coded file with blank columns.
d_path = OUT / "D_top30_topics_for_hrcs_coding.csv"
CODING_COLS = ["hrcs_health_category", "secondary_hrcs_category", "coding_status", "coding_notes"]
if d_path.exists():
    coded = pd.read_csv(d_path, dtype=str, keep_default_na=False)
    keep = [c for c in CODING_COLS if c in coded.columns]
    topics = topics.merge(coded[["topic_id"] + keep], on="topic_id", how="left")
for col in CODING_COLS:      # new topics get blank columns to code by hand
    topics[col] = topics[col].fillna("") if col in topics else ""
topics.to_csv(d_path, index=False)


# ----------------------------------------------------------------------------
# E. Completeness of award records
# ----------------------------------------------------------------------------
print("E. Checking award records ...")
AWARD_FIELDS = ("id,display_name,funder,funder_award_id,amount,currency,start_year,"
                "end_year,lead_investigator,institution_awarded,funded_outputs_count")


def award_fill_rates(filter_str: str, label: str) -> dict:
    """Download matching awards and report the % with each key field filled in."""
    try:
        awards = list(oa.paginate("awards", {"filter": filter_str, "select": AWARD_FIELDS}))
    except oa.OpenAlexError:   # a field in AWARD_FIELDS may not exist; retry without select
        awards = list(oa.paginate("awards", {"filter": filter_str}))
    if not awards:
        return {"set": label, "n_awards": 0}
    df = pd.DataFrame(awards)
    filled = lambda col: round(100 * df[col].map(is_filled).mean(), 1) if col in df else None
    linked = (round(100 * (df["funded_outputs_count"] > 0).mean(), 1)
              if "funded_outputs_count" in df else None)
    return {"set": label, "n_awards": len(df),
            "pct_amount": filled("amount"), "pct_start_year": filled("start_year"),
            "pct_lead_investigator": filled("lead_investigator"),
            "pct_institution": filled("institution_awarded"),
            "pct_linked_to_outputs": linked}


award_rows = []
gh_funders = oa.get("funders", {"filter": f"country_code:{COUNTRY}", "per_page": 100,
                                "select": "id,display_name"})["results"]
gh_ids = [oa.short_id(f["id"]) for f in gh_funders]
if gh_ids:
    award_rows.append(award_fill_rates(f"funder.id:{'|'.join(gh_ids)}",
                                       "Awards from Ghanaian funders"))
if AWARD_INSTITUTION_FILTER:
    award_rows.append(award_fill_rates(f"{AWARD_INSTITUTION_FILTER}:{COUNTRY}",
                                       "Awards held by Ghanaian institutions"))
award_completeness = pd.DataFrame(award_rows)
award_completeness.to_csv(OUT / "E_award_record_completeness.csv", index=False)


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
ORIGIN_COLOURS = {"Domestic (Ghana)": "#1b7837", "Foreign": "#4d4d4d", "Country unknown": "#bababa"}

# Fig 1: funding coverage
fig, ax = plt.subplots(figsize=(6.5, 3.5))
ax.plot(coverage["year"], coverage["pct_with_funder"], marker="o", color="#2166ac")
for _, r in coverage.iterrows():
    ax.annotate(f"n={int(r.total_works):,}", (r.year, r.pct_with_funder),
                textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7, color="#666")
ax.set_ylim(0, 100)
ax.set_xticks(list(YEARS))
ax.set_ylabel("Works naming ≥1 funder (%)")
ax.set_title("Funding metadata coverage, Ghana-affiliated health research", loc="left")
fig.tight_layout()
fig.savefig(OUT / "fig1_funding_coverage.png", dpi=200)

# Fig 2: domestic vs foreign share of funder-work links (parts of a whole)
cols = [c for c in ORIGIN_COLOURS if c in origin_share.columns]
fig, ax = plt.subplots(figsize=(6.5, 3.5))
origin_share[cols].plot(kind="bar", stacked=True, ax=ax, width=0.8,
                        color=[ORIGIN_COLOURS[c] for c in cols])
ax.set_ylabel("Share of funder–work links (%)")
ax.set_xlabel("")
ax.set_ylim(0, 100)
ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
ax.set_title("Where the named funders are based", loc="left")
plt.xticks(rotation=0)
fig.tight_layout()
fig.savefig(OUT / "fig2_domestic_vs_foreign.png", dpi=200)

# Fig 3: top 15 funders
plot_top = top.iloc[::-1]
fig, ax = plt.subplots(figsize=(6.5, 4.5))
ax.barh(plot_top["funder_name"].str.slice(0, 45), plot_top["n_works"],
        color=[ORIGIN_COLOURS[o] for o in plot_top["origin"]])
ax.set_xlabel(f"Works funded, {min(YEARS)}–{max(YEARS)}")
ax.set_title("Top 15 funders of Ghana-affiliated health research", loc="left")
fig.tight_layout()
fig.savefig(OUT / "fig3_top_funders.png", dpi=200)


# ----------------------------------------------------------------------------
# Summary printed for pasting back into the chat
# ----------------------------------------------------------------------------
print("\n=== SUMMARY ===")
print(coverage.to_string(index=False))
print("\nOrigin share of funder-work links (%):\n", origin_share.round(1).to_string())
print("\nTop 15 funders:\n", top.to_string(index=False))
print("\nAward record completeness:\n", award_completeness.to_string(index=False))
print("\n" + oa.cost_summary())
