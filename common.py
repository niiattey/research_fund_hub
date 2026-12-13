"""
common.py - helpers shared by the analysis scripts, so a fix lands everywhere at once.
"""

from pathlib import Path

import pandas as pd

COUNTRY = "GH"

# Publication years covered by every script. The newest years are incomplete:
# funding links are added months after publication, and END_YEAR may still be in progress.
START_YEAR = 2015
END_YEAR = 2026
YEARS = list(range(START_YEAR, END_YEAR + 1))
YEAR_SPAN = f"{START_YEAR}-{END_YEAR}"          # for OpenAlex filters
RECENT_SPAN = f"{END_YEAR - 1}-{END_YEAR}"      # "recent papers" (incomplete funding links)

# Funder country codes that are not a single country. OpenAlex codes a few
# EU bodies (e.g. NextGenerationEU) as "EU"; most EU programmes have no code at all.
SUPRANATIONAL_CODES = {"EU"}

DOMESTIC = "Domestic (Ghana)"
FOREIGN = "Foreign"
UNKNOWN = "Country unknown"   # supranational (EU) or no country code


def origin_of(country_code) -> str:
    """Classify a funder's country code as domestic, foreign or unknown/supranational."""
    if country_code is None or (isinstance(country_code, float) and pd.isna(country_code)):
        return UNKNOWN
    cc = str(country_code).strip()
    if not cc or cc in SUPRANATIONAL_CODES:
        return UNKNOWN
    return DOMESTIC if cc == COUNTRY else FOREIGN


def read_csv(path) -> pd.DataFrame:
    """Read a CSV without turning the ISO code "NA" (Namibia) into a missing value.

    pandas treats "NA", "N/A", "null" etc. as missing by default; here only
    truly empty cells count as missing.
    """
    return pd.read_csv(Path(path), keep_default_na=False, na_values=[""])


def is_filled(v) -> bool:
    """True if a field holds real content (not None, '', [] or a dict of nulls)."""
    if isinstance(v, dict):
        return any(is_filled(x) for x in v.values())
    if isinstance(v, (list, tuple)):
        return len(v) > 0
    return pd.notna(v) and v != ""


def short_aliases(aka: str, max_len: int = 40, max_n: int = 5) -> str:
    """Keep only short alternate names (where acronyms live) to keep the dashboard light."""
    return " | ".join([a for a in (aka or "").split(" | ") if a and len(a) <= max_len][:max_n])
