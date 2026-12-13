"""
04a_funder_aliases.py - Step 4a: fetch each funder's alternate names from OpenAlex
(acronyms such as "NIH" or "NIEHS", translations, older names) so the dashboard's
funder search finds a funder by acronym as well as by full name.

Reads the funder IDs in outputs/B_funder_work_links_by_year.csv and
outputs/H_air_climate_funder_links.csv (so run it after step 4); writes
outputs/B_funder_alternate_titles.csv and adds the names to outputs/map_data.json.
Cost: one call per 50 funders (~70 calls).
"""

import json
from pathlib import Path

import pandas as pd

import oa
from common import read_csv, short_aliases

OUT = Path("outputs")
MAX_ALIASES = 8          # per funder; keeps the embedded dashboard data small
MAX_ALIAS_LEN = 80

ids = sorted(set(read_csv(OUT / "B_funder_work_links_by_year.csv")["funder_id"])
             | set(read_csv(OUT / "H_air_climate_funder_links.csv")["funder_id"]))
print(f"Fetching alternate names for {len(ids)} funders ...")

rows = []
for i in range(0, len(ids), 50):
    batch = ids[i:i + 50]
    d = oa.get("funders", {"filter": f"openalex:{'|'.join(batch)}", "per_page": 100,
                           "select": "id,display_name,alternate_titles"})
    for rec in d["results"]:
        name = rec.get("display_name") or ""
        seen, aliases = {name.lower()}, []
        for alt in rec.get("alternate_titles") or []:
            alt = (alt or "").strip()
            if alt and len(alt) <= MAX_ALIAS_LEN and alt.lower() not in seen:
                seen.add(alt.lower())
                aliases.append(alt)
        rows.append({"funder_id": oa.short_id(rec["id"]),
                     "alternate_titles": " | ".join(aliases[:MAX_ALIASES])})

pd.DataFrame(rows).to_csv(OUT / "B_funder_alternate_titles.csv", index=False)
print(f"Saved {len(rows)} funders; {sum(bool(r['alternate_titles']) for r in rows)} have alternate names.")
# Add the (short) alternate names to the dashboard's funder list
map_path = OUT / "map_data.json"
if map_path.exists():
    aka = {r["funder_id"]: r["alternate_titles"] for r in rows}
    data = json.loads(map_path.read_text(encoding="utf-8"))
    for ds in data["datasets"].values():
        for f in ds.get("funders", []):
            f["aka"] = short_aliases(aka.get(f["id"], ""))
    map_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Updated {map_path} with alternate names.")
print(oa.cost_summary())
