"""
03_sensitivity_checks.py - Follow-up verification checks on the Ghana pilot:

  1. Fixed award completeness (real non-empty check via is_filled) + audit of
     amount_usd, amount_usd_basis, and recipient_countries.
     Also overwrites outputs/E_award_record_completeness.csv with the fixed table.
  2. Large-collaboration sensitivity: probe author-count filter name, then compare
     funding coverage and domestic/foreign funder share for full set vs <=20 and <=10 authors.
  3. Metadata lag comparison: funding coverage by year (2015-2024) for Ghana (GH),
     Kenya (KE), and all Global Health Sciences works.
"""

from pathlib import Path
import pandas as pd
import oa

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)
YEARS = range(2015, 2025)
HEALTH_DOMAIN_ID = "4"


def is_filled(v) -> bool:
    """True if a field holds real content (not None, '', [] or a dict of nulls)."""
    if isinstance(v, dict):
        return any(is_filled(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return len(v) > 0
    return pd.notna(v) and v != ""


# ============================================================================
# 1. FIXED AWARD COMPLETENESS + amount_usd / recipient_countries AUDIT
# ============================================================================
print("=== 1. FIXED AWARD RECORD COMPLETENESS ===")
AWARD_FIELDS = (
    "id,display_name,funder,funder_award_id,amount,currency,amount_usd,"
    "amount_usd_basis,start_year,end_year,lead_investigator,institution_awarded,"
    "recipient_countries,funded_outputs_count"
)


def audit_awards(filter_str: str, label: str) -> tuple[dict, pd.DataFrame]:
    awards = list(oa.paginate("awards", {"filter": filter_str, "select": AWARD_FIELDS}))
    df = pd.DataFrame(awards)
    filled = lambda col: round(100 * df[col].map(is_filled).mean(), 1) if col in df else None
    linked = (
        round(100 * (df["funded_outputs_count"] > 0).mean(), 1)
        if "funded_outputs_count" in df
        else None
    )
    row = {
        "set": label,
        "n_awards": len(df),
        "pct_amount": filled("amount"),
        "pct_amount_usd": filled("amount_usd"),
        "pct_start_year": filled("start_year"),
        "pct_lead_investigator": filled("lead_investigator"),
        "pct_institution": filled("institution_awarded"),
        "pct_recipient_countries": filled("recipient_countries"),
        "pct_linked_to_outputs": linked,
    }
    return row, df


gh_funders = oa.get(
    "funders",
    {"filter": "country_code:GH", "per_page": 100, "select": "id,display_name"},
)["results"]
gh_ids = [oa.short_id(f["id"]) for f in gh_funders]

row_gh_funder, df_gh_funder = audit_awards(
    f"funder.id:{'|'.join(gh_ids)}", "Awards from Ghanaian funders"
)
row_gh_inst, df_gh_inst = audit_awards(
    "institution_awarded.country_code:GH", "Awards held by Ghanaian institutions"
)

award_comp = pd.DataFrame([row_gh_funder, row_gh_inst])
# Save fixed E_award_record_completeness.csv matching 02_ghana_landscape.py schema
e_cols = [
    "set", "n_awards", "pct_amount", "pct_start_year",
    "pct_lead_investigator", "pct_institution", "pct_linked_to_outputs",
]
award_comp[e_cols].to_csv(OUT / "E_award_record_completeness.csv", index=False)
award_comp.to_csv(OUT / "E_award_record_completeness_extended.csv", index=False)
print(award_comp.to_string(index=False))

print("\nSample raw values of institution_awarded (Ghanaian funders):",
      df_gh_funder["institution_awarded"].head(3).tolist() if "institution_awarded" in df_gh_funder else "N/A")
if "amount_usd_basis" in df_gh_inst:
    print("\namount_usd_basis breakdown (Awards held by Ghanaian institutions):")
    print(df_gh_inst["amount_usd_basis"].value_counts(dropna=False).to_string())


# ============================================================================
# 2. LARGE COLLABORATIONS SENSITIVITY CHECK
# ============================================================================
print("\n=== 2. AUTHOR COUNT FILTER PROBE & SENSITIVITY CHECK ===")
base_gh = f"authorships.institutions.country_code:GH,primary_topic.domain.id:{HEALTH_DOMAIN_ID},publication_year:2015-2024"

working_filter_fmt = None
for candidate_label, expr in [
    ("authors_count:<21", "authors_count:<21"),
    ("authors_count:1-20", "authors_count:1-20"),
    ("author_count:<21", "author_count:<21"),
]:
    try:
        c = oa.count("works", f"{base_gh},{expr}")
        print(f"  [ok] {candidate_label} -> {c} works")
        if working_filter_fmt is None:
            working_filter_fmt = candidate_label.split(":")[0]
    except oa.OpenAlexError as err:
        print(f"  [FAILED] {candidate_label} -> {str(err).splitlines()[0]}")

# Load known funder countries from B_funders.csv to minimize API calls
funder_country: dict[str, str | None] = {}
b_funders_path = OUT / "B_funders.csv"
if b_funders_path.exists():
    bf = pd.read_csv(b_funders_path)
    for _, r in bf.iterrows():
        funder_country[r["funder_id"]] = None if pd.isna(r["country_code"]) else r["country_code"]


def ensure_funder_countries(fids: list[str]) -> None:
    missing = [fid for fid in fids if fid not in funder_country]
    for i in range(0, len(missing), 50):
        batch = missing[i:i + 50]
        d = oa.get(
            "funders",
            {"filter": f"openalex:{'|'.join(batch)}", "per_page": 100, "select": "id,country_code"},
        )
        for rec in d["results"]:
            funder_country[oa.short_id(rec["id"])] = rec.get("country_code")


def analyze_slice(label: str, extra_filter: str | None) -> tuple[dict, pd.DataFrame]:
    f_all = f"{base_gh},{extra_filter}" if extra_filter else base_gh
    total = oa.count("works", f_all)
    groups = list(oa.paginate("works", {"filter": f_all, "group_by": "funders.id:include_unknown"}))
    no_funder = sum(g["count"] for g in groups if g["key"] == "unknown")
    with_funder = total - no_funder

    # Also check 2015 vs 2024 coverage for this slice
    def year_cov(yr: int) -> float:
        fy = (
            f"authorships.institutions.country_code:GH,"
            f"primary_topic.domain.id:{HEALTH_DOMAIN_ID},publication_year:{yr}"
        )
        if extra_filter:
            fy += f",{extra_filter}"
        t = oa.count("works", fy)
        d = oa.get("works", {"filter": fy, "group_by": "funders.id:include_unknown", "per_page": 200})
        unk = next((g["count"] for g in d.get("group_by", []) if g["key"] == "unknown"), None)
        if unk is None:
            all_g = list(oa.paginate("works", {"filter": fy, "group_by": "funders.id:include_unknown"}))
            unk = sum(g["count"] for g in all_g if g["key"] == "unknown")
        return round(100 * (t - unk) / t, 1) if t else 0.0

    cov_2015 = year_cov(2015)
    cov_2024 = year_cov(2024)

    funder_rows = []
    fids = [oa.short_id(g["key"]) for g in groups if g["key"] != "unknown"]
    ensure_funder_countries(fids)
    for g in groups:
        if g["key"] == "unknown":
            continue
        fid = oa.short_id(g["key"])
        cc = funder_country.get(fid)
        origin = "Domestic (Ghana)" if cc == "GH" else ("Country unknown" if not cc else "Foreign")
        funder_rows.append({
            "funder_id": fid,
            "funder_name": g["key_display_name"],
            "origin": origin,
            "n_works": g["count"],
        })
    fdf = pd.DataFrame(funder_rows)
    total_links = int(fdf["n_works"].sum()) if not fdf.empty else 0
    by_origin = fdf.groupby("origin")["n_works"].sum() if not fdf.empty else pd.Series(dtype=int)
    pct = lambda o: round(100 * by_origin.get(o, 0) / total_links, 1) if total_links else 0.0

    summary = {
        "slice": label,
        "total_works": total,
        "works_with_funder": with_funder,
        "pct_with_funder": round(100 * with_funder / total, 1) if total else 0.0,
        "cov_2015_pct": cov_2015,
        "cov_2024_pct": cov_2024,
        "total_funder_links": total_links,
        "pct_domestic": pct("Domestic (Ghana)"),
        "pct_foreign": pct("Foreign"),
        "pct_unknown_country": pct("Country unknown"),
    }
    return summary, fdf.sort_values("n_works", ascending=False).head(10)


if working_filter_fmt:
    sens_rows = []
    top_tables = {}
    for label, expr in [
        ("Full set (all authors)", None),
        ("<=20 authors", f"{working_filter_fmt}:<21"),
        ("<=10 authors", f"{working_filter_fmt}:<11"),
    ]:
        s, top10 = analyze_slice(label, expr)
        sens_rows.append(s)
        top_tables[label] = top10

    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(OUT / "F_author_cap_sensitivity.csv", index=False)
    print("\nAuthor-cap sensitivity summary:")
    print(sens_df.to_string(index=False))
    for label in ("<=20 authors", "<=10 authors"):
        print(f"\nTop 10 funders ({label}):")
        print(top_tables[label].to_string(index=False))


# ============================================================================
# 3. METADATA LAG CHECK: GHANA (GH) vs KENYA (KE) vs GLOBAL HEALTH SCIENCES
# ============================================================================
print("\n=== 3. METADATA LAG CHECK: GHANA vs KENYA vs GLOBAL HEALTH SCIENCES ===")


def coverage_by_year(country_code: str | None) -> pd.DataFrame:
    rows = []
    for yr in YEARS:
        parts = [f"primary_topic.domain.id:{HEALTH_DOMAIN_ID}", f"publication_year:{yr}"]
        if country_code:
            parts.insert(0, f"authorships.institutions.country_code:{country_code}")
        fstr = ",".join(parts)
        total = oa.count("works", fstr)
        d = oa.get("works", {"filter": fstr, "group_by": "funders.id:include_unknown", "per_page": 200})
        unk = next((g["count"] for g in d.get("group_by", []) if g["key"] == "unknown"), None)
        if unk is None:
            all_g = list(oa.paginate("works", {"filter": fstr, "group_by": "funders.id:include_unknown"}))
            unk = sum(g["count"] for g in all_g if g["key"] == "unknown")
        rows.append({
            "year": yr,
            "total_works": total,
            "works_with_funder": total - unk,
            "pct_with_funder": round(100 * (total - unk) / total, 1) if total else 0.0,
        })
    return pd.DataFrame(rows)


gh_cov = pd.read_csv(OUT / "A_funding_coverage_by_year.csv")
ke_cov = coverage_by_year("KE")
gl_cov = coverage_by_year(None)

lag_df = pd.DataFrame({
    "year": gh_cov["year"],
    "GH_total": gh_cov["total_works"],
    "GH_pct_funder": gh_cov["pct_with_funder"].round(1),
    "KE_total": ke_cov["total_works"],
    "KE_pct_funder": ke_cov["pct_with_funder"],
    "Global_total": gl_cov["total_works"],
    "Global_pct_funder": gl_cov["pct_with_funder"],
})
lag_df.to_csv(OUT / "G_metadata_lag_comparison.csv", index=False)
print(lag_df.to_string(index=False))

print("\n" + oa.cost_summary())
