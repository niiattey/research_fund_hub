"""
01_probe_schema.py - STEP 1: check the API key and confirm field/filter names.

The OpenAlex funding data model (funders, awards) changed in 2025-2026, so
before the main analysis we confirm, against the live API, every field and
filter name that 02_ghana_landscape.py relies on. Each check prints [ok] or
[FAILED] with OpenAlex's own error message. Nothing is saved.

Run:
    python 01_probe_schema.py > probe_output.txt
Then paste probe_output.txt back into the chat before running step 2.
Cost: about 15 API calls.
"""

import json

import oa

COUNTRY = "GH"
GH_WORKS = f"authorships.institutions.country_code:{COUNTRY},publication_year:2015-2024"


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def try_get(label: str, path: str, params: dict):
    """Call the API; print [ok]/[FAILED] instead of crashing."""
    try:
        data = oa.get(path, params)
        print(f"[ok] {label}")
        return data
    except oa.OpenAlexError as err:
        print(f"[FAILED] {label}\n    {err}")
        return None


# 1. Key works and Ghana filter works -------------------------------------
section("1. API key and Ghana-affiliated works, 2015-2024")
print("API key found in environment:", bool(oa.API_KEY))
d = try_get("works filtered by Ghana affiliation", "works", {"filter": GH_WORKS, "per_page": 1})
if d:
    print("Ghana-affiliated works:", d["meta"]["count"])

# 2. Domain ids: confirm which id is Health Sciences ------------------------
section("2. Ghana works by primary-topic domain (confirm the Health Sciences id)")
d = try_get("group_by primary_topic.domain.id", "works",
            {"filter": GH_WORKS, "group_by": "primary_topic.domain.id"})
if d:
    for g in d["group_by"]:
        print(f"  {g['key']:<45} {g['key_display_name']:<20} {g['count']}")

# 3. What funder and award information looks like on a work -----------------
section("3. Funder and award fields on three Ghana health works")
health = GH_WORKS + ",primary_topic.domain.id:4"
d = try_get("works with select=funders,awards", "works",
            {"filter": health, "per_page": 3, "select": "id,display_name,funders,awards"})
if d is None:  # select failed: show the full list of field names instead
    d = try_get("works without select", "works", {"filter": health, "per_page": 1})
    if d and d["results"]:
        print("Fields on a work:", sorted(d["results"][0].keys()))
if d:
    print(json.dumps(d["results"], indent=1)[:3000])

# 4. Can we group works by funder? -------------------------------------------
section("4. Ghana health works in 2023, grouped by funder (incl. no funder)")
d = try_get("group_by funders.id:include_unknown", "works",
            {"filter": f"authorships.institutions.country_code:{COUNTRY},"
                       "primary_topic.domain.id:4,publication_year:2023",
             "group_by": "funders.id:include_unknown", "per_page": 200})
if d:
    print("Works matched:", d["meta"]["count"], "| funder groups returned:", len(d["group_by"]))
    unknown = [g for g in d["group_by"] if g["key"] == "unknown"]
    print("Works with no funder (unknown bucket):", unknown[0]["count"] if unknown else "not returned")
    for g in sorted(d["group_by"], key=lambda g: -g["count"])[:10]:
        print(f"  {g['count']:>6}  {g['key_display_name']}  ({oa.short_id(g['key'])})")

# 5. Award object and candidate filters ---------------------------------------
section("5. Award object fields and award filters by country")
d = try_get("one award", "awards", {"per_page": 1})
if d and d["results"]:
    print("Fields on an award:", sorted(d["results"][0].keys()))
for f in [f"institution_awarded.country_code:{COUNTRY}",
          f"institutions_awarded.country_code:{COUNTRY}",
          f"lead_investigator.affiliation.country_code:{COUNTRY}",
          f"funder.country_code:{COUNTRY}"]:
    d = try_get(f"awards filter {f}", "awards", {"filter": f, "per_page": 1})
    if d:
        print("    matching awards:", d["meta"]["count"])

# 6. Ghanaian funders known to OpenAlex --------------------------------------
section("6. Funders with country_code GH")
d = try_get("funders filter country_code", "funders",
            {"filter": f"country_code:{COUNTRY}", "per_page": 100,
             "select": "id,display_name,works_count,awards_count"})
if d:
    print("Ghanaian funders:", d["meta"]["count"])
    for f in d["results"]:
        print(f"  {oa.short_id(f['id']):<14} works={str(f.get('works_count')):<6} "
              f"awards={str(f.get('awards_count')):<6} {f['display_name']}")

# 7. Batch lookup of funders by id (used in step 2) ---------------------------
section("7. Batch funder lookup syntax")
nih = "F4320332161"  # NIH, the example in the OpenAlex funder docs
for key in ("openalex", "ids.openalex"):
    d = try_get(f"funders filter {key}:<id>|<id>", "funders",
                {"filter": f"{key}:{nih}", "per_page": 1})
    if d:
        print("    returned:", [r["display_name"] for r in d["results"]])

print("\n" + oa.cost_summary())
