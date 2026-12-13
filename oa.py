"""
oa.py - minimal OpenAlex API client used by the proof-of-concept scripts.

Handles: API key, polite-pool email, retries on rate limits / server errors,
cursor paging (for both result lists and group_by buckets), and a running
tally of calls and cost (OpenAlex reports meta.cost_usd on each response).

Set these environment variables before running:
    OPENALEX_API_KEY   your key from openalex.org (account settings)
    OPENALEX_EMAIL     your email (optional, identifies you to OpenAlex)
"""

import os
import time
from pathlib import Path

import requests


def _load_dotenv() -> None:
    """Load KEY=VALUE pairs from project .env (and ~/.env fallback) into os.environ."""
    preexisting = set(os.environ)
    for env_path in (Path(__file__).resolve().parent / ".env", Path.home() / ".env"):
        try:
            if not env_path.is_file():
                continue
            file_vals: dict[str, str] = {}
            for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key:
                    file_vals[key] = value
            for key, value in file_vals.items():
                if key not in preexisting and key not in os.environ:
                    os.environ[key] = value
        except OSError:
            continue


_load_dotenv()

BASE_URL = "https://api.openalex.org"
API_KEY = os.environ.get("OPENALEX_API_KEY")
EMAIL = os.environ.get("OPENALEX_EMAIL")

_session = requests.Session()

# Running totals, printed at the end of each script
n_calls = 0
total_cost_usd = 0.0


class OpenAlexError(RuntimeError):
    """Raised when OpenAlex rejects a request (bad filter, bad field, etc.)."""


def _mask(text: str) -> str:
    """Hide the API key if it appears in an error message."""
    return text.replace(API_KEY, "***") if API_KEY else text


def get(path: str, params: dict | None = None, retries: int = 6) -> dict:
    """GET one OpenAlex endpoint and return the parsed JSON.

    Retries with exponential backoff on 429 (rate limit) and 5xx errors.
    Any other non-200 status raises OpenAlexError with OpenAlex's message,
    which usually names the invalid filter or field.
    """
    global n_calls, total_cost_usd

    params = dict(params or {})
    if API_KEY:
        params["api_key"] = API_KEY
    if EMAIL:
        params["mailto"] = EMAIL

    url = f"{BASE_URL}/{path.lstrip('/')}"
    for attempt in range(retries):
        try:
            r = _session.get(url, params=params, timeout=90)
        except requests.exceptions.RequestException:   # dropped connection, timeout, etc.
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            data = r.json()
            n_calls += 1
            total_cost_usd += (data.get("meta") or {}).get("cost_usd") or 0.0
            return data
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(2 ** attempt)
            continue
        raise OpenAlexError(_mask(f"HTTP {r.status_code} for {r.url}\n{r.text[:400]}"))
    raise OpenAlexError(_mask(f"Gave up after {retries} retries: {url}"))


def paginate(path: str, params: dict):
    """Yield every item across all cursor pages.

    Works for normal lists (yields `results`) and for a single-field
    `group_by` (yields the group buckets). OpenAlex allows up to 100 results
    or 200 groups per page.
    """
    is_grouped = "group_by" in params
    params = dict(params)
    params["per_page"] = 200 if is_grouped else 100
    params["cursor"] = "*"
    while params["cursor"]:
        data = get(path, params)
        yield from (data.get("group_by") if is_grouped else data.get("results")) or []
        params["cursor"] = (data.get("meta") or {}).get("next_cursor")


def count(path: str, filter_str: str) -> int:
    """Number of records matching a filter (one cheap call, no records downloaded)."""
    return get(path, {"filter": filter_str, "per_page": 1})["meta"]["count"]


def short_id(openalex_url) -> str:
    """'https://openalex.org/F4320332161' -> 'F4320332161' (leaves 'unknown' as is)."""
    return openalex_url.rsplit("/", 1)[-1] if isinstance(openalex_url, str) else openalex_url


def cost_summary() -> str:
    return f"API calls: {n_calls} | reported cost: US${total_cost_usd:.4f}"
