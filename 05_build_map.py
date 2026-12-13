"""
05_build_map.py - Generates the self-contained interactive map (docs/index.html)
for GitHub Pages from outputs/map_data.json.

Run:
    python 05_build_map.py
Then open docs/index.html in a browser or publish docs/ via GitHub Pages.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "outputs" / "map_data.json"
OUT_HTML = ROOT / "docs" / "index.html"
OUT_HTML.parent.mkdir(exist_ok=True)

# Lookup for every funder country code in outputs/map_data.json (the build stops if one is missing):
# ISO-2 -> (ISO-3166 numeric ID string for world-atlas/countries-110m.json, Name, [lon, lat])
COUNTRY_META = {
    "AE": ("784", "United Arab Emirates", [54.37, 24.45]),
    "AR": ("032", "Argentina", [-63.62, -38.42]),
    "AT": ("040", "Austria", [14.55, 47.52]),
    "AU": ("036", "Australia", [133.78, -25.27]),
    "AZ": ("031", "Azerbaijan", [47.58, 40.14]),
    "BD": ("050", "Bangladesh", [90.36, 23.68]),
    "BE": ("056", "Belgium", [4.47, 50.50]),
    "BG": ("100", "Bulgaria", [25.49, 42.73]),
    "BH": ("048", "Bahrain", [50.55, 26.07]),
    "BJ": ("204", "Benin", [2.32, 9.31]),
    "BN": ("096", "Brunei", [114.73, 4.54]),
    "BR": ("076", "Brazil", [-51.93, -14.24]),
    "BW": ("072", "Botswana", [24.68, -22.33]),
    "CA": ("124", "Canada", [-106.35, 56.13]),
    "CH": ("756", "Switzerland", [8.23, 46.82]),
    "CL": ("152", "Chile", [-71.54, -35.68]),
    "CM": ("120", "Cameroon", [12.35, 7.37]),
    "CN": ("156", "China", [104.20, 35.86]),
    "CO": ("170", "Colombia", [-74.30, 4.57]),
    "CR": ("188", "Costa Rica", [-83.75, 9.75]),
    "CU": ("192", "Cuba", [-77.78, 21.52]),
    "CY": ("196", "Cyprus", [33.43, 35.13]),
    "CZ": ("203", "Czechia", [15.47, 49.82]),
    "DE": ("276", "Germany", [10.45, 51.17]),
    "DK": ("208", "Denmark", [9.50, 56.26]),
    "DZ": ("012", "Algeria", [1.66, 28.03]),
    "EC": ("218", "Ecuador", [-78.18, -1.83]),
    "EE": ("233", "Estonia", [25.01, 58.60]),
    "EG": ("818", "Egypt", [30.80, 26.82]),
    "ES": ("724", "Spain", [-3.75, 40.46]),
    "ET": ("231", "Ethiopia", [40.49, 9.15]),
    "EU": ("", "European Union (coded EU)", [4.35, 50.85]),
    "EU_UNKNOWN": ("", "Supranational / Country Unknown (mostly EU)", [4.35, 50.85]),
    "FI": ("246", "Finland", [25.75, 61.92]),
    "FJ": ("242", "Fiji", [178.07, -17.71]),
    "FR": ("250", "France", [2.21, 46.23]),
    "GA": ("266", "Gabon", [11.61, -0.80]),
    "GB": ("826", "United Kingdom", [-3.44, 55.38]),
    "GH": ("288", "Ghana (Domestic)", [-1.02, 7.95]),
    "GR": ("300", "Greece", [21.82, 39.07]),
    "GT": ("320", "Guatemala", [-90.23, 15.78]),
    "HK": ("344", "Hong Kong", [114.17, 22.32]),
    "HR": ("191", "Croatia", [15.20, 45.10]),
    "HU": ("348", "Hungary", [19.50, 47.16]),
    "ID": ("360", "Indonesia", [113.92, -0.79]),
    "IE": ("372", "Ireland", [-8.24, 53.41]),
    "IL": ("376", "Israel", [34.85, 31.05]),
    "IN": ("356", "India", [78.96, 20.59]),
    "IQ": ("368", "Iraq", [43.68, 33.22]),
    "IR": ("364", "Iran", [53.69, 32.43]),
    "IS": ("352", "Iceland", [-19.02, 64.96]),
    "IT": ("380", "Italy", [12.57, 41.87]),
    "JM": ("388", "Jamaica", [-77.30, 18.11]),
    "JO": ("400", "Jordan", [36.24, 30.59]),
    "JP": ("392", "Japan", [138.25, 36.20]),
    "KE": ("404", "Kenya", [37.91, -0.02]),
    "KR": ("410", "South Korea", [127.77, 35.91]),
    "KW": ("414", "Kuwait", [47.48, 29.31]),
    "KZ": ("398", "Kazakhstan", [66.92, 48.02]),
    "LB": ("422", "Lebanon", [35.86, 33.85]),
    "LK": ("144", "Sri Lanka", [80.77, 7.87]),
    "LT": ("440", "Lithuania", [23.88, 55.17]),
    "LU": ("442", "Luxembourg", [6.13, 49.82]),
    "LV": ("428", "Latvia", [24.60, 56.88]),
    "MA": ("504", "Morocco", [-7.09, 31.79]),
    "MC": ("492", "Monaco", [7.42, 43.73]),
    "MN": ("496", "Mongolia", [103.85, 46.86]),
    "MO": ("446", "Macao", [113.54, 22.20]),
    "MU": ("480", "Mauritius", [57.55, -20.35]),
    "MW": ("454", "Malawi", [34.30, -13.25]),
    "MX": ("484", "Mexico", [-102.55, 23.63]),
    "MY": ("458", "Malaysia", [101.98, 4.21]),
    "NA": ("516", "Namibia", [17.08, -22.56]),
    "DO": ("214", "Dominican Republic", [-70.16, 18.74]),
    "GF": ("254", "French Guiana", [-53.13, 3.93]),
    "HN": ("340", "Honduras", [-86.24, 15.20]),
    "LI": ("438", "Liechtenstein", [9.55, 47.17]),
    "UZ": ("860", "Uzbekistan", [64.59, 41.38]),
    "NG": ("566", "Nigeria", [8.68, 9.08]),
    "NL": ("528", "Netherlands", [5.29, 52.13]),
    "NO": ("578", "Norway", [8.47, 60.47]),
    "NP": ("524", "Nepal", [84.12, 28.39]),
    "NZ": ("554", "New Zealand", [174.89, -40.90]),
    "OM": ("512", "Oman", [55.98, 21.47]),
    "PA": ("591", "Panama", [-80.78, 8.54]),
    "PE": ("604", "Peru", [-75.02, -9.19]),
    "PH": ("608", "Philippines", [121.77, 12.88]),
    "PK": ("586", "Pakistan", [69.35, 30.38]),
    "PL": ("616", "Poland", [19.15, 51.92]),
    "PS": ("275", "Palestine", [35.23, 31.95]),
    "PT": ("620", "Portugal", [-8.22, 39.40]),
    "QA": ("634", "Qatar", [51.18, 25.35]),
    "RO": ("642", "Romania", [24.97, 45.94]),
    "RS": ("688", "Serbia", [21.01, 44.02]),
    "RU": ("643", "Russia", [105.32, 61.52]),
    "RW": ("646", "Rwanda", [29.87, -1.94]),
    "SA": ("682", "Saudi Arabia", [45.08, 23.89]),
    "SE": ("752", "Sweden", [18.64, 60.13]),
    "SG": ("702", "Singapore", [103.82, 1.35]),
    "SI": ("705", "Slovenia", [15.00, 46.15]),
    "SK": ("703", "Slovakia", [19.70, 48.67]),
    "SL": ("694", "Sierra Leone", [-11.78, 8.46]),
    "SN": ("686", "Senegal", [-14.45, 14.50]),
    "TH": ("764", "Thailand", [100.99, 15.87]),
    "TN": ("788", "Tunisia", [9.54, 33.89]),
    "TR": ("792", "Turkey", [35.24, 38.96]),
    "TW": ("158", "Taiwan", [120.96, 23.70]),
    "TZ": ("834", "Tanzania", [34.89, -6.37]),
    "UG": ("800", "Uganda", [32.29, 1.37]),
    "US": ("840", "United States", [-95.71, 37.09]),
    "UY": ("858", "Uruguay", [-55.77, -32.52]),
    "VN": ("704", "Vietnam", [108.28, 14.06]),
    "ZA": ("710", "South Africa", [22.94, -30.56]),
    "ZM": ("894", "Zambia", [27.85, -13.13]),
    "ZW": ("716", "Zimbabwe", [29.15, -19.02]),
}

data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
data["country_meta"] = {
    code: {"num": num, "name": name, "coords": coords}
    for code, (num, name, coords) in COUNTRY_META.items()
}

# Validate all codes in datasets are mapped
missing = set()
for ds in data["datasets"].values():
    for c in ds["countries"]:
        if c not in COUNTRY_META:
            missing.add(c)
if missing:
    raise ValueError(f"Unmapped country codes: {missing}")

EMBEDDED_JSON = json.dumps(data, separators=(",", ":"))

# Figures quoted in the page's static text come from the data, not typed by hand,
# so they cannot drift from map_data.json.
_h, _a = data["datasets"]["health"], data["datasets"]["air_climate"]
_years = data["years"]
_cov = {r["year"]: r for r in _h["coverage_by_year"]}
_y0, _y1 = _years[0], _years[-1]
_cap = {r["slice"]: r for r in data["benchmarks"]["author_cap"]}
_full, _le20, _le10 = _cap["Full set (all authors)"], _cap["<=20 authors"], _cap["<=10 authors"]
TEXT_FIGURES = {
    "__HEALTH_WORKS__": f"{_h['total_works']:,}",
    "__AIR_WORKS__": f"{_a['total_works']:,}",
    "__Y0__": str(_y0),
    "__Y1__": str(_y1),
    "__PERIOD__": f"{_y0}–{_y1}",
    "__RECENT__": f"{_y1 - 1}–{_y1}",
    "__FUNDED_Y0__": f"{_cov[_y0]['funded']:,}",
    "__FUNDED_Y1__": f"{_cov[_y1]['funded']:,}",
    "__FUNDED_X__": f"{_cov[_y1]['funded'] / _cov[_y0]['funded']:.1f}",
    "__NOFUND_Y0__": f"{_cov[_y0]['total'] - _cov[_y0]['funded']:,}",
    "__NOFUND_Y1__": f"{_cov[_y1]['total'] - _cov[_y1]['funded']:,}",
    "__BIG_WORKS_PCT__": f"{100 * (_full['total_works'] - _le20['total_works']) / _full['total_works']:.1f}",
    "__BIG_LINKS_PCT__": f"{100 * (_full['total_funder_links'] - _le20['total_funder_links']) / _full['total_funder_links']:.1f}",
    "__LE10_FOREIGN__": f"{_le10['pct_foreign']:.1f}",
    "__AIR_LE20_FOREIGN__": f"{_a['le20_summary']['pct_foreign']:.1f}",
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' >         <defs><clipPath id='gh-clip'><path d='M42.7,1.8L42.0,4.8L46.0,9.9L46.0,17.0L46.9,24.6L49.3,28.2L47.2,36.9L48.0,41.7L50.5,47.9L52.7,51.2L37.6,56.9L32.3,60.2L23.6,63L15.1,60.3L15.5,56.5L11.3,48.1L13.8,37.2L17.9,29.1L15.3,15.2L14.0,7.9L14.3,2.3L30.9,1.9L35.2,2.6L38.3,1Z'/></clipPath></defs>         <g clip-path='url(%23gh-clip)'>           <rect x='0' y='0' width='64' height='21.3' fill='%23ce1126'/>           <rect x='0' y='21.3' width='64' height='21.4' fill='%23fcd116'/>           <rect x='0' y='42.7' width='64' height='21.3' fill='%23006b3f'/>           <path d='M31 25.2l2.2 6.6h7l-5.6 4.1 2.1 6.7-5.7-4.1-5.7 4.1 2.1-6.7-5.6-4.1h7z' fill='%23000'/>         </g>         <path d='M42.7,1.8L42.0,4.8L46.0,9.9L46.0,17.0L46.9,24.6L49.3,28.2L47.2,36.9L48.0,41.7L50.5,47.9L52.7,51.2L37.6,56.9L32.3,60.2L23.6,63L15.1,60.3L15.5,56.5L11.3,48.1L13.8,37.2L17.9,29.1L15.3,15.2L14.0,7.9L14.3,2.3L30.9,1.9L35.2,2.6L38.3,1Z' fill='none' stroke='%230f172a' stroke-width='1.2' stroke-linejoin='round'/>       </svg>" />
<title>Who Funds Ghana's Health Research? — Interactive OpenAlex Landscape (__PERIOD__)</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/topojson-client@3/dist/topojson-client.min.js"></script>
<style>
  :root {
    --bg: #f6f8fb;
    --surface: #ffffff;
    --surface-soft: #f1f5f9;
    --border: #e2e8f0;
    --ink: #0f172a;
    --ink-muted: #0f172a;
    --ink-subtle: #0f172a;
    --accent: #1d4ed8;
    --accent-soft: #eff6ff;
    --ghana: #059669;
    --ghana-soft: #ecfdf5;
    --amber: #d97706;
    --amber-soft: #fffbeb;
    --rose: #dc2626;
    --radius: 14px;
    --shadow: 0 1px 3px rgba(15, 23, 42, 0.06), 0 4px 16px rgba(15, 23, 42, 0.04);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
  }
  .wrap { max-width: 1380px; margin: 0 auto; padding: 24px 24px 56px; }
  .title-block { display: flex; align-items: center; gap: 16px; }
  .gh-logo { width: 64px; height: 64px; flex: none; }
  @media (max-width: 600px) { .gh-logo { width: 44px; height: 44px; } }

  /* Header */
  header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 18px;
    margin-bottom: 20px;
  }
  .kicker {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 4px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
  }
  h1 {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    font-size: clamp(26px, 3vw, 34px);
    font-weight: 600;
    margin: 0 0 6px;
    letter-spacing: -0.02em;
    color: var(--ink);
  }
  .subtitle {
    margin: 0;
    color: var(--ink-muted);
    font-size: 14.5px;
    max-width: 740px;
  }
  .author-links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
    font-size: 12.5px;
  }
  .pill-link {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 12px;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--ink);
    text-decoration: none;
    font-weight: 500;
    transition: border-color 0.15s, background 0.15s;
  }
  .pill-link:hover { border-color: var(--accent); color: var(--accent); }

  /* Dataset Switcher */
  .switcher-bar {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
  }
  .segmented {
    display: inline-flex;
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 4px;
    border-radius: 12px;
    box-shadow: var(--shadow);
  }
  .seg-btn {
    border: 0;
    background: transparent;
    padding: 9px 16px;
    border-radius: 9px;
    font-family: inherit;
    font-size: 13.5px;
    font-weight: 600;
    color: var(--ink-muted);
    cursor: pointer;
    transition: all 0.16s ease;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .seg-btn.active {
    background: var(--ink);
    color: #fff;
  }
  .seg-badge {
    font-size: 11px;
    font-weight: 600;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(255,255,255,0.16);
  }
  .seg-btn:not(.active) .seg-badge {
    background: var(--surface-soft);
    color: var(--ink-subtle);
  }
  .seg-badge.alert { background: #fef3c7; color: #92400e; }
  .seg-btn.active .seg-badge.alert { background: #f59e0b; color: #0f172a; }

  /* KPI Strip */
  .kpis {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 18px;
  }
  @media (max-width: 960px) { .kpis { grid-template-columns: repeat(2, 1fr); } }
  @media (max-width: 520px) { .kpis { grid-template-columns: 1fr; } }
  .kpi {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 15px 18px;
    box-shadow: var(--shadow);
  }
  .kpi-label {
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--ink-subtle);
    margin-bottom: 6px;
  }
  .kpi-value {
    font-size: 27px;
    font-weight: 600;
    letter-spacing: -0.02em;
    line-height: 1.15;
    color: var(--ink);
  }
  .kpi-value.ghana { color: var(--ghana); }
  .kpi-value.foreign { color: var(--accent); }
  .kpi-note {
    margin-top: 5px;
    font-size: 12px;
    color: var(--ink-muted);
  }

  /* Main Split Map + Inspector */
  .main-grid {
    display: grid;
    grid-template-columns: minmax(0, 2.15fr) minmax(320px, 1fr);
    gap: 18px;
    margin-bottom: 22px;
  }
  @media (max-width: 1020px) { .main-grid { grid-template-columns: 1fr; } }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: var(--shadow);
    overflow: hidden;
  }
  .map-toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
    background: #fcfdff;
  }
  .toolbar-group {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }
  .btn-sm {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink);
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 6px 11px;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.14s;
  }
  .btn-sm:hover { border-color: var(--accent); color: var(--accent); }
  .btn-sm.active { background: var(--accent); border-color: var(--accent); color: #fff; }
  .btn-sm.amber { border-color: #fcd34d; background: var(--amber-soft); color: #92400e; }
  .btn-sm.amber:hover { border-color: var(--amber); }

  .year-slider-wrap {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--ink-muted);
    background: var(--surface-soft);
    padding: 4px 10px;
    border-radius: 8px;
  }
  .year-slider-wrap input[type="range"] { width: 125px; accent-color: var(--accent); cursor: pointer; }
  .year-badge {
    min-width: 68px;
    text-align: center;
    color: var(--ink);
    font-variant-numeric: tabular-nums;
  }

  .map-stage {
    position: relative;
    background: radial-gradient(circle at 50% 42%, #f8fbff 0%, #eef4fb 100%);
    min-height: 490px;
  }
  #world-map { width: 100%; height: 500px; display: block; cursor: grab; }
  #world-map:active { cursor: grabbing; }

  .country-path {
    stroke: #ffffff;
    stroke-width: 0.6;
    transition: opacity 0.15s, stroke-width 0.15s;
    cursor: pointer;
  }
  .country-path:hover { stroke: #0f172a; stroke-width: 1.4; }
  .country-path.selected { stroke: #0f172a; stroke-width: 2; }

  .flow-arc {
    fill: none;
    stroke-linecap: round;
    pointer-events: stroke;
    cursor: pointer;
    transition: opacity 0.18s;
  }
  @keyframes pulseRing {
    0% { r: 5; opacity: 0.9; }
    100% { r: 16; opacity: 0; }
  }
  .ghana-pulse {
    fill: none;
    stroke: var(--ghana);
    stroke-width: 2;
    animation: pulseRing 2.4s ease-out infinite;
  }

  .map-legend {
    position: absolute;
    left: 14px;
    bottom: 14px;
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(6px);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
    font-size: 11.5px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.08);
  }
  .legend-title { font-weight: 700; color: var(--ink); margin-bottom: 6px; }
  .legend-scale {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 6px;
  }
  .legend-grad {
    width: 120px;
    height: 10px;
    border-radius: 4px;
    background: linear-gradient(90deg, #dbeafe, #60a5fa, #2563eb, #1e3a8a);
  }
  .legend-row { display: flex; align-items: center; gap: 10px; color: var(--ink-muted); }
  .dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

  .map-tooltip {
    position: absolute;
    pointer-events: none;
    display: none;
    background: rgba(15, 23, 42, 0.95);
    color: #fff;
    padding: 9px 12px;
    border-radius: 9px;
    font-size: 12px;
    max-width: 250px;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.25);
    z-index: 20;
  }
  .map-tooltip .tt-title { font-weight: 700; font-size: 13px; margin-bottom: 3px; }
  .map-tooltip .tt-sub { color: #cbd5e1; font-size: 11.5px; }

  /* Inspector Sidebar */
  .inspector {
    display: flex;
    flex-direction: column;
    max-height: 558px;
  }
  .inspector-head {
    padding: 14px 16px;
    border-bottom: 1px solid var(--border);
    background: #fcfdff;
  }
  .inspector-head h2 {
    margin: 0 0 2px;
    font-size: 15.5px;
    font-weight: 700;
  }
  .inspector-head p {
    margin: 0;
    font-size: 12px;
    color: var(--ink-subtle);
  }
  .search-box {
    width: 100%;
    margin-top: 10px;
    padding: 7px 10px;
    border-radius: 8px;
    border: 1px solid var(--border);
    font-family: inherit;
    font-size: 12.5px;
    outline: none;
  }
  .search-box:focus { border-color: var(--accent); }
  .inspector-body {
    padding: 12px 16px 16px;
    overflow-y: auto;
    flex: 1;
  }

  .country-row {
    display: grid;
    grid-template-columns: 24px 1fr auto;
    gap: 8px;
    align-items: center;
    padding: 8px 8px;
    border-radius: 8px;
    cursor: pointer;
    transition: background 0.12s;
  }
  .country-row:hover { background: var(--surface-soft); }
  .country-rank {
    font-size: 11.5px;
    font-weight: 700;
    color: var(--ink-subtle);
    font-variant-numeric: tabular-nums;
  }
  .country-name { font-size: 13px; font-weight: 600; color: var(--ink); }
  .country-bar-bg {
    height: 5px;
    background: #e2e8f0;
    border-radius: 99px;
    margin-top: 4px;
    overflow: hidden;
  }
  .country-bar-fill { height: 100%; border-radius: 99px; background: var(--accent); }
  .country-bar-fill.gh { background: var(--ghana); }
  .country-bar-fill.eu { background: var(--amber); }
  .country-val {
    text-align: right;
    font-size: 12.5px;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
  }
  .country-pct { display: block; font-size: 11px; font-weight: 500; color: var(--ink-subtle); }

  .detail-back {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    border: 0;
    background: var(--surface-soft);
    color: var(--ink);
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    padding: 5px 10px;
    border-radius: 7px;
    cursor: pointer;
    margin-bottom: 12px;
  }
  .detail-back:hover { background: #e2e8f0; }
  .detail-stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 10px 0 14px;
  }
  .stat-mini {
    background: var(--surface-soft);
    border-radius: 9px;
    padding: 8px 10px;
  }
  .stat-mini span { display: block; font-size: 10.5px; color: var(--ink-subtle); font-weight: 600; text-transform: uppercase; }
  .stat-mini strong { font-size: 16px; color: var(--ink); }
  .funder-item {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 8px;
    padding: 7px 0;
    border-bottom: 1px solid #f1f5f9;
    font-size: 12.5px;
  }
  .funder-item a { color: var(--ink); text-decoration: none; font-weight: 500; }
  .search-section-label {
    font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;
    color: var(--ink-subtle); margin: 12px 0 6px;
  }
  .funder-hit { cursor: pointer; }
  .funder-hit:hover { background: #f8fafc; }
  .funder-hit-country { display: block; font-size: 11.5px; color: var(--ink-subtle); font-weight: 400; }
  .funder-item a:hover { color: var(--accent); text-decoration: underline; }
  .funder-right { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
  .funder-count { font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }
  .mini-oa-link {
    font-size: 10.5px;
    font-weight: 600;
    color: var(--accent);
    background: var(--accent-soft);
    padding: 2px 6px;
    border-radius: 5px;
    text-decoration: none;
  }
  .mini-oa-link:hover { background: #dbeafe; text-decoration: none; }
  .paper-card {
    padding: 9px 10px;
    border: 1px solid var(--border);
    border-radius: 9px;
    background: #fcfdff;
    margin-bottom: 8px;
  }
  .paper-card-title {
    display: block;
    font-size: 12.3px;
    font-weight: 600;
    color: var(--ink);
    text-decoration: none;
    line-height: 1.35;
    margin-bottom: 4px;
  }
  .paper-card-title:hover { color: var(--accent); text-decoration: underline; }
  .paper-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
    font-size: 11px;
    color: var(--ink-subtle);
  }
  .oa-badge {
    font-size: 10px;
    font-weight: 700;
    color: #065f46;
    background: #d1fae5;
    padding: 1px 6px;
    border-radius: 99px;
  }
  .btn-oa-block {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    width: 100%;
    margin-top: 8px;
    padding: 8px 12px;
    border-radius: 8px;
    background: var(--ink);
    color: #fff;
    text-decoration: none;
    font-size: 12px;
    font-weight: 600;
  }
  .btn-oa-block:hover { background: var(--accent); }

  /* Bottom Evidence Tabs */
  .tabs-card { padding: 18px 20px 22px; }
  .tab-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
    margin-bottom: 16px;
  }
  .tab-btn {
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--ink-muted);
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    padding: 7px 13px;
    border-radius: 8px;
    cursor: pointer;
  }
  .tab-btn.active { background: var(--ink); border-color: var(--ink); color: #fff; }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; }
  .panel-grid {
    display: grid;
    grid-template-columns: minmax(0, 1.55fr) minmax(260px, 1fr);
    gap: 22px;
    align-items: center;
  }
  @media (max-width: 880px) { .panel-grid { grid-template-columns: 1fr; } }
  .panel-note {
    background: var(--surface-soft);
    border-radius: 11px;
    padding: 14px 16px;
    font-size: 13px;
    color: var(--ink-muted);
  }
  .panel-note h3 { margin: 0 0 6px; font-size: 14.5px; color: var(--ink); }
  .panel-note ul { margin: 8px 0 0; padding-left: 18px; }
  .panel-note li { margin-bottom: 5px; }
  .panel-note .method-note { margin: 12px 0 0; padding-top: 12px; border-top: 1px solid var(--border); font-size: 13px; color: var(--ink-subtle); }
  #tab-lag .panel-note { font-size: 15px; line-height: 1.6; padding: 20px 22px; }
  #tab-lag .panel-note h3 { font-size: 17px; margin-bottom: 10px; }
  #tab-lag .panel-note h4 { font-size: 15px; color: var(--ink); margin: 16px 0 4px; }
  #tab-lag .panel-note p { margin: 0 0 10px; }
  #tab-lag .panel-note li { margin-bottom: 8px; }
  .chart-title { margin: 0 0 2px; font-size: 17px; font-weight: 600; color: var(--ink); }
  .chart-sub { margin: 0 0 10px; font-size: 13.5px; color: var(--ink-subtle); }
  .reasons-block { margin-top: 18px; padding: 18px 22px; background: var(--surface-soft); border-radius: 11px; font-size: 14.5px; line-height: 1.6; color: var(--ink-muted); }
  .reasons-block h4 { margin: 0 0 10px; font-size: 16px; color: var(--ink); }
  .reason-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
  .reasons-intro { margin: 0 0 10px; }
  @media (max-width: 760px) { .reason-grid { grid-template-columns: 1fr; gap: 10px; } }
  .reason-grid strong { color: var(--ink); }
  .reasons-block .method-note { margin: 14px 0 0; padding-top: 12px; border-top: 1px solid var(--border); font-size: 13px; color: var(--ink-subtle); }
  .panel-grid { align-items: start; }

  table.clean {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.8px;
  }
  table.clean th, table.clean td {
    padding: 9px 10px;
    border-bottom: 1px solid var(--border);
    text-align: left;
  }
  table.clean th {
    font-size: 11.5px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--ink-subtle);
    background: #f8fafc;
  }
  table.clean td.num, table.clean th.num { text-align: right; font-variant-numeric: tabular-nums; }
  .meter {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    width: 100%;
  }
  .meter-track {
    flex: 1;
    height: 8px;
    background: #e2e8f0;
    border-radius: 99px;
    overflow: hidden;
    min-width: 60px;
  }
  .meter-fill { height: 100%; border-radius: 99px; }

  footer {
    margin-top: 26px;
    font-size: 12px;
    color: var(--ink-subtle);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    gap: 10px;
    border-top: 1px solid var(--border);
    padding-top: 14px;
  }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="title-block">
      <svg class="gh-logo" viewBox="0 0 64 64" role="img" aria-label="Map of Ghana">
        <defs><clipPath id="gh-clip"><path d="M42.7,1.8L42.0,4.8L46.0,9.9L46.0,17.0L46.9,24.6L49.3,28.2L47.2,36.9L48.0,41.7L50.5,47.9L52.7,51.2L37.6,56.9L32.3,60.2L23.6,63L15.1,60.3L15.5,56.5L11.3,48.1L13.8,37.2L17.9,29.1L15.3,15.2L14.0,7.9L14.3,2.3L30.9,1.9L35.2,2.6L38.3,1Z"/></clipPath></defs>
        <g clip-path="url(#gh-clip)">
          <rect x="0" y="0" width="64" height="21.3" fill="#ce1126"/>
          <rect x="0" y="21.3" width="64" height="21.4" fill="#fcd116"/>
          <rect x="0" y="42.7" width="64" height="21.3" fill="#006b3f"/>
          <path d="M31 25.2l2.2 6.6h7l-5.6 4.1 2.1 6.7-5.7-4.1-5.7 4.1 2.1-6.7-5.6-4.1h7z" fill="#000"/>
        </g>
        <path d="M42.7,1.8L42.0,4.8L46.0,9.9L46.0,17.0L46.9,24.6L49.3,28.2L47.2,36.9L48.0,41.7L50.5,47.9L52.7,51.2L37.6,56.9L32.3,60.2L23.6,63L15.1,60.3L15.5,56.5L11.3,48.1L13.8,37.2L17.9,29.1L15.3,15.2L14.0,7.9L14.3,2.3L30.9,1.9L35.2,2.6L38.3,1Z" fill="none" stroke="#0f172a" stroke-width="1.2" stroke-linejoin="round"/>
      </svg>
      <div>
        <div class="kicker">OpenAlex Health Research Funding Landscape · Proof of Concept</div>
        <h1>Who Funds Ghana's Health Research?</h1>
        <p class="subtitle">
          An interactive map of funder geography, coverage gaps, and collaboration sensitivity
          for Ghana-affiliated health &amp; air-pollution/climate research in OpenAlex (__PERIOD__).
        </p>
      </div>
    </div>
    <div class="author-links">
      <a class="pill-link" href="https://niiattey.github.io/personal_page/" target="_blank" rel="noopener">Patrick Attey-Yeboah · UCC</a>
      <a class="pill-link" href="https://github.com/niiattey/research_fund_hub" target="_blank" rel="noopener">GitHub Repo</a>
      <a class="pill-link" href="https://openalex.org" target="_blank" rel="noopener">Data: OpenAlex API</a>
    </div>
  </header>

  <div class="switcher-bar">
    <div class="segmented" role="tablist" aria-label="Dataset selector">
      <button class="seg-btn active" id="btn-ds-health" data-ds="health">
        All Ghana Health Sciences
        <span class="seg-badge">__HEALTH_WORKS__ works · Domain 4</span>
      </button>
      <button class="seg-btn" id="btn-ds-air" data-ds="air_climate">
        Air Pollution &amp; Climate Health
        <span class="seg-badge alert">__AIR_WORKS__ works · Domain 3 Blind Spot</span>
      </button>
    </div>
    <div style="font-size:12.5px; color:var(--ink-subtle);">
      Click any country on the map or in the leaderboard to inspect its top funders in OpenAlex.
    </div>
  </div>

  <section class="kpis" id="kpi-strip"></section>

  <section class="main-grid">
    <div class="card">
      <div class="map-toolbar">
        <div class="toolbar-group">
          <button class="btn-sm active" id="btn-all-years">All (__PERIOD__)</button>
          <div class="year-slider-wrap">
            <button class="btn-sm" id="btn-play" style="padding:3px 8px;">&#9654; Play</button>
            <input type="range" id="year-slider" min="__Y0__" max="__Y1__" value="__Y1__" step="1" aria-label="Year slider" />
            <span class="year-badge" id="year-label">__PERIOD__</span>
          </div>
        </div>
        <div class="toolbar-group">
          <label style="display:inline-flex;align-items:center;gap:6px;font-size:12.5px;font-weight:600;color:var(--ink-muted);cursor:pointer;">
            <input type="checkbox" id="chk-arcs" checked style="accent-color:var(--accent);" />
            Flow arcs (Top 15)
          </label>
          <button class="btn-sm amber" id="btn-eu-unknown">EU / Unknown Country</button>
          <button class="btn-sm" id="btn-reset-zoom">Reset Zoom</button>
        </div>
      </div>

      <div class="map-stage" id="map-stage">
        <svg id="world-map" role="img" aria-label="World map of funders supporting Ghana health research"></svg>
        <div class="map-tooltip" id="map-tooltip"></div>
        <div class="map-legend">
          <div class="legend-title" id="legend-title">Funder–work links (log scale)</div>
          <div class="legend-scale">
            <span>1</span>
            <div class="legend-grad"></div>
            <span id="legend-max">8,679</span>
          </div>
          <div class="legend-row">
            <span><span class="dot" style="background:#059669;"></span> Ghana (Domestic)</span>
            <span><span class="dot" style="background:#cbd5e1;"></span> 0 links</span>
          </div>
        </div>
      </div>
    </div>

    <aside class="card inspector">
      <div class="inspector-head">
        <h2 id="inspector-title">Top Funder Countries</h2>
        <p id="inspector-sub">Ranked by funder–work links to Ghana (__PERIOD__)</p>
        <input type="text" class="search-box" id="country-search" placeholder="Search countries or funders (e.g. United Kingdom, Wellcome)..." aria-label="Search funder countries or funding institutions" />
      </div>
      <div class="inspector-body" id="inspector-body"></div>
    </aside>
  </section>

  <section class="card tabs-card">
    <div class="tab-bar" role="tablist">
      <button class="tab-btn active" data-tab="lag">1. Funding Coverage Trend</button>
      <button class="tab-btn" data-tab="sensitivity">2. Large-Collaboration Sensitivity</button>
      <button class="tab-btn" data-tab="hrcs">3. Seed HRCS Topic Crosswalk</button>
      <button class="tab-btn" data-tab="papers">4. Read Papers on OpenAlex &#8599;</button>
    </div>

    <div class="tab-panel active" id="tab-lag">
      <div class="panel-grid">
        <div class="chart-col">
          <h3 class="chart-title">Share of papers that name at least one funder</h3>
          <p class="chart-sub">Any funder, Ghanaian or foreign. Ghana-affiliated vs. all Health Sciences papers worldwide, __PERIOD__. Shaded years are still incomplete.</p>
          <div id="chart-lag"></div>
        </div>
        <div class="panel-note">
          <h3>Why is Ghana's funded share falling?</h3>
          <p>
            The number of Ghana papers naming a funder grew <strong>__FUNDED_X__&times;</strong>, from __FUNDED_Y0__ in __Y0__ to __FUNDED_Y1__ in __Y1__.
            But papers with no funder recorded grew even faster, from __NOFUND_Y0__ to __NOFUND_Y1__, so the share went down.
          </p>
        </div>
      </div>
      <div class="reasons-block">
        <h4>Possible reasons</h4>
        <p class="reasons-intro">A paper with no funder in OpenAlex is not necessarily unfunded; it means no funder was recorded.</p>
        <div class="reason-grid">
          <div><strong>Funding is not captured.</strong> OpenAlex does not read the paper itself. It takes funding from the metadata publishers send to Crossref, and it can only match funders in its registry. If a journal does not send the funding statement, or the funder is not listed (the Clean Air Fund, for example), the funder is lost.</div>
          <div><strong>Recent papers are not linked yet.</strong> Funding for the newest papers is often added months after publication, so the __RECENT__ values (shaded) will likely rise. __Y1__ is also still in progress: the data were retrieved in December __Y1__. The global share also fell over the same two years, which points to indexing lag rather than a real change.</div>
        </div>
        <p class="method-note">
          <strong>Methodology note:</strong> Funder shares elsewhere on this page count funder–paper links, so a paper with three funders counts once for each.
          97.3% of "domestic" Ghanaian links are universities rather than national health research funders.
        </p>
      </div>
    </div>

    <div class="tab-panel" id="tab-sensitivity">
      <div class="panel-grid">
        <div id="chart-sensitivity"></div>
        <div class="panel-note">
          <h3>Do mega-consortia explain foreign dominance?</h3>
          <p>
            Papers with <strong>&gt;20 authors</strong> (e.g. Global Burden of Disease &amp; AMR studies) are only
            <strong>__BIG_WORKS_PCT__%</strong> of Ghana's health works yet generate <strong>__BIG_LINKS_PCT__%</strong> of all funder–work links.
          </p>
          <ul>
            <li>Capping at <strong>&le;20 authors</strong> moves University of Ghana to #1 ahead of NIH (1,215 vs. 1,092 links).</li>
            <li>Even at <strong>&le;10 authors</strong>, foreign funders still hold <strong>__LE10_FOREIGN__%</strong> of links (and <strong>__AIR_LE20_FOREIGN__%</strong> in Air Pollution &amp; Climate Health at &le;20 authors).</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="tab-hrcs">
      <div class="panel-grid">
        <div id="chart-hrcs"></div>
        <div class="panel-note">
          <h3>Seed crosswalk: Top 30 topics &rarr; UK HRCS Health Categories</h3>
          <p>
            Mapped using the official 21 HRCS Health Categories (AI-drafted, flagged for manual verification and dual-coder Cohen's &kappa; in the full study).
          </p>
          <ul>
            <li><strong>Infectious diseases</strong> (malaria, HIV, TB, AMR, hepatitis B, COVID-19; official HRCS label: <em>Infection</em>) and <strong>Reproductive health &amp; childbirth</strong> dominate Ghana's top 30 Health Sciences topics.</li>
            <li>Cross-cutting topics like <em>Child Nutrition &amp; Water Access</em> and <em>Diabetes &amp; Cardiovascular Risks</em> demonstrate why HRCS proportional apportioning is needed.</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="tab-panel" id="tab-papers">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;">
        <div>
          <strong id="papers-heading" style="font-size:14.5px;">Featured Papers — All Ghana Health Sciences</strong>
          <div style="font-size:12px;color:var(--ink-subtle);">Click any title or button to read the paper directly on OpenAlex or access Open Access full text / DOI.</div>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
          <input type="text" class="search-box" id="paper-search" placeholder="Filter by title, topic, or funder..." style="margin:0;width:240px;" />
          <a id="btn-explore-openalex" class="btn-sm active" href="https://openalex.org" target="_blank" rel="noopener" style="text-decoration:none;">Explore Full Set on OpenAlex &#8599;</a>
        </div>
      </div>
      <div id="papers-table-wrap" style="overflow-x:auto;"></div>
    </div>
  </section>

  <footer>
    <div>Independent project, not affiliated with or endorsed by OpenAlex. Data from the OpenAlex API (CC0), retrieved Dec 2026 · MIT License</div>
  </footer>
</div>

<script>
const APP_DATA = __EMBEDDED_JSON__;
const GHANA_COORDS = [-0.187, 5.6037]; // Accra, Ghana
const Y0 = APP_DATA.years[0], Y1 = APP_DATA.years[APP_DATA.years.length - 1];
const PERIOD = `${Y0}–${Y1}`;

const state = {
  datasetKey: "health",
  year: "all",
  selectedCountry: null,
  showArcs: true,
  searchQuery: "",
  playTimer: null,
  worldGeo: null,
};

// Map ISO numeric -> ISO2 for world-atlas lookup
const numToIso2 = {};
Object.entries(APP_DATA.country_meta).forEach(([iso2, meta]) => {
  if (meta.num) numToIso2[meta.num] = iso2;
});

const fmt = d3.format(",");

function getDataset() {
  return APP_DATA.datasets[state.datasetKey];
}

function getCountryLinks(ds, iso2) {
  const rec = ds.countries[iso2];
  if (!rec) return 0;
  if (state.year === "all") return rec.total_links;
  return rec.by_year[String(state.year)] || 0;
}

function getActiveTotals(ds) {
  let totalLinks = 0, domestic = 0, foreign = 0, unknown = 0, activeCountries = 0;
  Object.keys(ds.countries).forEach((iso2) => {
    const v = getCountryLinks(ds, iso2);
    if (v <= 0) return;
    totalLinks += v;
    if (iso2 === "GH") {
      domestic += v;
      activeCountries++;
    } else if (iso2 === "EU_UNKNOWN" || iso2 === "EU") {
      unknown += v;
    } else {
      foreign += v;
      activeCountries++;
    }
  });
  let totalWorks = ds.total_works, fundedWorks = ds.works_with_funder, pctFunded = ds.pct_with_funder;
  if (state.year !== "all") {
    const yrRec = ds.coverage_by_year.find((r) => r.year === Number(state.year));
    if (yrRec) {
      totalWorks = yrRec.total;
      fundedWorks = yrRec.funded;
      pctFunded = yrRec.pct;
    }
  }
  return {
    totalWorks,
    fundedWorks,
    pctFunded,
    totalLinks,
    domestic,
    foreign,
    unknown,
    activeCountries,
    pctDomestic: totalLinks ? ((100 * domestic) / totalLinks).toFixed(1) : "0.0",
    pctForeign: totalLinks ? ((100 * foreign) / totalLinks).toFixed(1) : "0.0",
    pctUnknown: totalLinks ? ((100 * unknown) / totalLinks).toFixed(1) : "0.0",
  };
}

function renderKPIs() {
  const ds = getDataset();
  const t = getActiveTotals(ds);
  const periodLabel = state.year === "all" ? PERIOD : String(state.year);
  const capPcts = APP_DATA.benchmarks.author_cap.map((r) => Number(r.pct_foreign));
  const foreignSub =
    state.datasetKey === "health"
      ? `${fmt(t.foreign)} of ${fmt(t.totalLinks)} links (${Math.round(Math.min(...capPcts))}%–${Math.round(Math.max(...capPcts))}% across author caps)`
      : `${fmt(t.foreign)} of ${fmt(t.totalLinks)} links (${ds.le20_summary.pct_foreign}% even for &le;20 authors)`;
  const nCountries = Object.keys(ds.countries).filter((k) => k !== "EU_UNKNOWN" && k !== "EU").length;
  document.getElementById("country-search").placeholder = `Search ${nCountries} countries or ${fmt((ds.funders || []).length)} funders (e.g. United Kingdom, Wellcome)...`;
  const domSub =
    state.datasetKey === "health"
      ? `${fmt(t.domestic)} links &middot; 97.3% from universities`
      : `${fmt(t.domestic)} links &middot; mostly UG &amp; KNUST`;

  document.getElementById("kpi-strip").innerHTML = `
    <div class="kpi">
      <div class="kpi-label">Ghana Works (${periodLabel})</div>
      <div class="kpi-value">${fmt(t.totalWorks)}</div>
      <div class="kpi-note"><strong>${t.pctFunded}%</strong> (${fmt(t.fundedWorks)}) name &ge;1 funder</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Foreign Funder Share</div>
      <div class="kpi-value foreign">${t.pctForeign}%</div>
      <div class="kpi-note">${foreignSub}</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Domestic (Ghana) Share</div>
      <div class="kpi-value ghana">${t.pctDomestic}%</div>
      <div class="kpi-note">${domSub}</div>
    </div>
    <div class="kpi">
      <div class="kpi-label">Active Funder Countries</div>
      <div class="kpi-value">${t.activeCountries}</div>
      <div class="kpi-note">+ ${fmt(t.unknown)} supranational/unknown (${t.pctUnknown}%)</div>
    </div>
  `;
}

// D3 Map Setup
const svg = d3.select("#world-map");
const mapW = 860, mapH = 500;
svg.attr("viewBox", `0 0 ${mapW} ${mapH}`);
const mapG = svg.append("g");
const landLayer = mapG.append("g").attr("class", "land-layer");
const arcLayer = mapG.append("g").attr("class", "arc-layer");
const markerLayer = mapG.append("g").attr("class", "marker-layer");

const projection = d3.geoNaturalEarth1().scale(158).translate([mapW / 2, mapH / 2 + 18]);
const pathGen = d3.geoPath(projection);

const zoom = d3.zoom()
  .scaleExtent([1, 7])
  .on("zoom", (event) => mapG.attr("transform", event.transform));
svg.call(zoom);

document.getElementById("btn-reset-zoom").addEventListener("click", () => {
  svg.transition().duration(450).call(zoom.transform, d3.zoomIdentity);
});

const tooltip = document.getElementById("map-tooltip");
const stage = document.getElementById("map-stage");

function showTooltip(event, html) {
  const rect = stage.getBoundingClientRect();
  tooltip.innerHTML = html;
  tooltip.style.display = "block";
  const x = Math.min(rect.width - 260, Math.max(10, event.clientX - rect.left + 14));
  const y = Math.min(rect.height - 90, Math.max(10, event.clientY - rect.top - 10));
  tooltip.style.left = x + "px";
  tooltip.style.top = y + "px";
}
function hideTooltip() { tooltip.style.display = "none"; }

function updateMap() {
  if (!state.worldGeo) return;
  const ds = getDataset();
  const t = getActiveTotals(ds);

  const foreignVals = Object.keys(ds.countries)
    .filter((k) => k !== "GH" && k !== "EU_UNKNOWN" && k !== "EU")
    .map((k) => getCountryLinks(ds, k))
    .filter((v) => v > 0);
  const maxVal = d3.max(foreignVals) || 10;
  document.getElementById("legend-max").textContent = fmt(maxVal);

  const colorScale = d3.scaleSequentialLog()
    .domain([1, Math.max(2, maxVal)])
    .interpolator(d3.interpolateBlues);

  // Countries choropleth
  landLayer.selectAll("path.country-path")
    .data(state.worldGeo.features, (d) => d.id)
    .join("path")
    .attr("class", (d) => {
      const iso2 = numToIso2[String(d.id).padStart(3, "0")];
      return "country-path" + (iso2 && iso2 === state.selectedCountry ? " selected" : "");
    })
    .attr("d", pathGen)
    .attr("fill", (d) => {
      const iso2 = numToIso2[String(d.id).padStart(3, "0")];
      if (!iso2) return "#e2e8f0";
      if (iso2 === "GH") return "#059669";
      const v = getCountryLinks(ds, iso2);
      if (v <= 0) return "#e2e8f0";
      return colorScale(Math.max(1, v));
    })
    .on("mousemove", (event, d) => {
      const numId = String(d.id).padStart(3, "0");
      const iso2 = numToIso2[numId];
      const name = iso2 && APP_DATA.country_meta[iso2] ? APP_DATA.country_meta[iso2].name : (d.properties.name || "Unknown");
      const v = iso2 ? getCountryLinks(ds, iso2) : 0;
      const pct = t.totalLinks ? ((100 * v) / t.totalLinks).toFixed(1) : "0.0";
      const rec = iso2 ? ds.countries[iso2] : null;
      const topLine = rec && rec.top_funders[0] ? `<div class="tt-sub" style="margin-top:3px;">Top: ${rec.top_funders[0].name}</div>` : "";
      showTooltip(
        event,
        `<div class="tt-title">${name}</div>
         <div class="tt-sub">${v > 0 ? `<strong>${fmt(v)}</strong> funder–work links (${pct}%)` : "No recorded funder links"}</div>
         ${v > 0 ? topLine : ""}`
      );
    })
    .on("mouseleave", hideTooltip)
    .on("click", (event, d) => {
      const iso2 = numToIso2[String(d.id).padStart(3, "0")];
      if (iso2 && ds.countries[iso2]) {
        state.selectedCountry = iso2;
        updateAll();
      }
    });

  // Curved flow arcs from top 15 foreign countries to Ghana
  arcLayer.selectAll("*").remove();
  if (state.showArcs) {
    const ghXY = projection(GHANA_COORDS);
    const ranked = Object.keys(ds.countries)
      .filter((k) => k !== "GH" && k !== "EU_UNKNOWN" && k !== "EU" && APP_DATA.country_meta[k])
      .map((k) => ({ iso2: k, val: getCountryLinks(ds, k), meta: APP_DATA.country_meta[k] }))
      .filter((r) => r.val > 0)
      .sort((a, b) => b.val - a.val)
      .slice(0, 15);

    const widthScale = d3.scaleSqrt().domain([1, maxVal]).range([1.1, 4.8]);

    arcLayer.selectAll("path.flow-arc")
      .data(ranked, (d) => d.iso2)
      .join("path")
      .attr("class", "flow-arc")
      .attr("d", (d) => {
        const src = projection(d.meta.coords);
        const dx = ghXY[0] - src[0];
        const dy = ghXY[1] - src[1];
        const dist = Math.hypot(dx, dy);
        const mx = (src[0] + ghXY[0]) / 2;
        const my = (src[1] + ghXY[1]) / 2 - Math.min(115, dist * 0.24);
        return `M${src[0]},${src[1]} Q${mx},${my} ${ghXY[0]},${ghXY[1]}`;
      })
      .attr("stroke", (d) => (d.iso2 === state.selectedCountry ? "#0f172a" : "#2563eb"))
      .attr("stroke-width", (d) => widthScale(d.val))
      .attr("opacity", (d) => {
        if (state.selectedCountry && state.selectedCountry !== "GH") {
          return d.iso2 === state.selectedCountry ? 0.95 : 0.14;
        }
        return 0.56;
      })
      .on("mousemove", (event, d) => {
        const pct = t.totalLinks ? ((100 * d.val) / t.totalLinks).toFixed(1) : "0.0";
        showTooltip(
          event,
          `<div class="tt-title">${d.meta.name} &rarr; Ghana</div>
           <div class="tt-sub"><strong>${fmt(d.val)}</strong> funder–work links (${pct}%)</div>`
        );
      })
      .on("mouseleave", hideTooltip)
      .on("click", (event, d) => {
        state.selectedCountry = d.iso2;
        updateAll();
      });
  }

  // Ghana destination pulse marker
  markerLayer.selectAll("*").remove();
  const ghXY = projection(GHANA_COORDS);
  markerLayer.append("circle").attr("cx", ghXY[0]).attr("cy", ghXY[1]).attr("class", "ghana-pulse");
  markerLayer.append("circle")
    .attr("cx", ghXY[0])
    .attr("cy", ghXY[1])
    .attr("r", 4.5)
    .attr("fill", "#059669")
    .attr("stroke", "#ffffff")
    .attr("stroke-width", 1.8)
    .style("cursor", "pointer")
    .on("click", () => { state.selectedCountry = "GH"; updateAll(); });
}

function buildSparklineSVG(byYear, color) {
  const years = APP_DATA.years;
  const vals = years.map((y) => byYear[String(y)] || 0);
  const w = 270, h = 62, padX = 8, padY = 8;
  const maxV = Math.max(1, ...vals);
  const x = (i) => padX + (i / (years.length - 1)) * (w - 2 * padX);
  const y = (v) => h - padY - (v / maxV) * (h - 2 * padY);
  const pts = vals.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const area = `${padX},${h - padY} ${pts} ${w - padX},${h - padY}`;
  return `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:64px;display:block;margin:6px 0 4px;">
      <polygon points="${area}" fill="${color}" fill-opacity="0.12"></polygon>
      <polyline points="${pts}" fill="none" stroke="${color}" stroke-width="2.2" stroke-linejoin="round"></polyline>
      ${vals.map((v, i) => `<circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="2.6" fill="${color}"><title>${years[i]}: ${fmt(v)} links</title></circle>`).join("")}
    </svg>
    <div style="display:flex;justify-content:space-between;font-size:10.5px;color:var(--ink-subtle);margin-bottom:12px;">
      <span>${Y0} (${fmt(vals[0])})</span><span>Peak: ${fmt(maxV)}</span><span>${Y1} (${fmt(vals[vals.length - 1])})</span>
    </div>
  `;
}

function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function funderLinks(f) {
  if (state.year === "all") return f.links;
  return f.by_year[String(state.year)] || 0;
}

// Funding institutions whose name matches the search text (case-insensitive), most links first.
function renderFunderMatches(ds, q) {
  if (q.length < 2) return "";
  // Match the full name or any OpenAlex alternate name (acronyms like NIH, NIEHS, USAID).
  // Short queries (<=5 letters) must match a whole alternate name or word, so "nih"
  // finds NIH but not every name that merely contains those letters.
  const words = (text) => text.toLowerCase().split(/[^a-z0-9&]+/).filter(Boolean);
  const matchAlias = (f) => {
    const aliases = (f.aka || "").split(" | ").filter(Boolean);
    return aliases.find((a) => (q.length <= 5 ? a.toLowerCase() === q || words(a).includes(q) : a.toLowerCase().includes(q)));
  };
  const hits = (ds.funders || [])
    .map((f) => ({ f, nameHit: q.length <= 3 ? words(f.name).some((w) => w.startsWith(q)) : f.name.toLowerCase().includes(q), alias: matchAlias(f) }))
    .filter((h) => (h.nameHit || h.alias) && funderLinks(h.f) > 0)
    .sort((a, b) => funderLinks(b.f) - funderLinks(a.f));
  const label = `<div class="search-section-label">Funding institutions (${fmt(hits.length)})</div>`;
  if (!hits.length) {
    return label + `<div style="padding:4px 2px 10px;color:var(--ink-subtle);font-size:13px;">No funder in this dataset/period matches. Either OpenAlex has no record of this funder (it can only match funders in its registry), or no paper here was linked to it.</div>`;
  }
  const shown = hits.slice(0, 30);
  return label + shown.map(({ f, nameHit, alias }) => {
    const iso = f.cc && ds.countries[f.cc] ? f.cc : "EU_UNKNOWN";
    const where = f.cc ? (APP_DATA.country_meta[f.cc] || { name: f.cc }).name : "Supranational / country unknown";
    return `
      <div class="funder-item funder-hit" data-iso="${iso}" title="Click to open ${esc(where)}">
        <span>
          <a href="https://openalex.org/${f.id}" target="_blank" rel="noopener">${esc(f.name)}</a>
          <span class="funder-hit-country">${esc(where)}${f.cc === "GH" ? " · Domestic" : ""}${!nameHit && alias ? ` · also known as “${esc(alias)}”` : ""}</span>
        </span>
        <span class="funder-right">
          <span class="funder-count">${fmt(funderLinks(f))}</span>
          <a class="mini-oa-link" href="${buildOpenAlexWorksUrl(ds, "funders.id:" + f.id)}" target="_blank" rel="noopener" title="Read Ghana papers naming this funder on OpenAlex">Papers &#8599;</a>
        </span>
      </div>`;
  }).join("") + (hits.length > shown.length
    ? `<div style="padding:6px 2px;color:var(--ink-subtle);font-size:12px;">Showing top ${shown.length} of ${fmt(hits.length)}; type more to narrow.</div>`
    : "");
}

function buildOpenAlexWorksUrl(ds, extraFilter) {
  let base = ds.openalex_base_filter || "";
  if (state.year !== "all") {
    base = base.replace(/publication_year:\\d{4}-\\d{4}/, "publication_year:" + state.year);
  }
  const full = extraFilter ? base + "," + extraFilter : base;
  return "https://openalex.org/works?filter=" + encodeURIComponent(full);
}

function renderInspector() {
  const ds = getDataset();
  const t = getActiveTotals(ds);
  const body = document.getElementById("inspector-body");
  const titleEl = document.getElementById("inspector-title");
  const subEl = document.getElementById("inspector-sub");
  const searchEl = document.getElementById("country-search");
  const periodLabel = state.year === "all" ? PERIOD : String(state.year);

  if (state.selectedCountry && ds.countries[state.selectedCountry]) {
    const iso2 = state.selectedCountry;
    const rec = ds.countries[iso2];
    const meta = APP_DATA.country_meta[iso2] || { name: iso2 };
    const val = getCountryLinks(ds, iso2);
    const pct = t.totalLinks ? ((100 * val) / t.totalLinks).toFixed(1) : "0.0";
    const color = iso2 === "GH" ? "#059669" : (iso2 === "EU_UNKNOWN" || iso2 === "EU" ? "#d97706" : "#1d4ed8");
    const originTag = iso2 === "GH" ? "Domestic (Ghana)" : (iso2 === "EU_UNKNOWN" || iso2 === "EU" ? "Supranational / Unknown" : "Foreign");

    titleEl.textContent = meta.name;
    subEl.textContent = `${originTag} · ${ds.label} (${periodLabel})`;
    searchEl.style.display = "none";

    const extraNote =
      iso2 === "GH"
        ? `<div style="background:#ecfdf5;border:1px solid #a7f3d0;border-radius:8px;padding:8px 10px;font-size:12px;color:#065f46;margin-bottom:10px;">
             <strong>Note:</strong> 97.3% of domestic links are universities (UG, KNUST, Noguchi, UHAS, UCC), not national health research funders.
           </div>`
        : iso2 === "EU_UNKNOWN"
        ? `<div style="background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:8px 10px;font-size:12px;color:#78350f;margin-bottom:10px;">
             <strong>OpenAlex data-quality issue:</strong> EU programmes (European Commission, Horizon 2020, FP7, ERC) appear as 9+ separate funder IDs with <code>country_code: null</code>.
           </div>`
        : "";

    const topFids = rec.top_funders.map((f) => f.id).join("|");
    const browseCountryUrl = buildOpenAlexWorksUrl(ds, topFids ? `funders.id:${topFids}` : "");
    const samplePapers = rec.sample_papers || [];
    const samplePapersHtml = samplePapers.length
      ? `
      <div style="font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:var(--ink-subtle);margin:14px 0 8px;">
        Sample Papers (Read on OpenAlex)
      </div>
      ${samplePapers
        .map((p) => {
          const readUrl = p.oa_url || p.doi;
          return `
          <div class="paper-card">
            <a class="paper-card-title" href="${p.openalex_url}" target="_blank" rel="noopener">${p.title}</a>
            <div class="paper-meta">
              <span>${p.year || ""}</span>
              <span>&middot; ${fmt(p.citations)} cites</span>
              ${p.is_oa ? '<span class="oa-badge">Open Access</span>' : ""}
              <a class="mini-oa-link" href="${p.openalex_url}" target="_blank" rel="noopener">OpenAlex &#8599;</a>
              ${readUrl ? `<a class="mini-oa-link" href="${readUrl}" target="_blank" rel="noopener" style="background:#ecfdf5;color:#065f46;">Full Text &#8599;</a>` : ""}
            </div>
          </div>`;
        })
        .join("")}`
      : "";

    body.innerHTML = `
      <button class="detail-back" id="btn-back-list">&larr; All Funder Countries</button>
      ${extraNote}
      <div class="detail-stats">
        <div class="stat-mini"><span>Links</span><strong>${fmt(val)}</strong></div>
        <div class="stat-mini"><span>Share</span><strong>${pct}%</strong></div>
        <div class="stat-mini"><span>Funders</span><strong>${fmt(rec.distinct_funders)}</strong></div>
      </div>
      <div style="font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:var(--ink-subtle);">
        Annual Trend (${PERIOD})
      </div>
      ${buildSparklineSVG(rec.by_year, color)}
      <div style="font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.04em;color:var(--ink-subtle);margin-bottom:6px;">
        Top Funders (click to open in OpenAlex)
      </div>
      <div>
        ${rec.top_funders
          .map(
            (f) => `
          <div class="funder-item">
            <a href="https://openalex.org/${f.id}" target="_blank" rel="noopener">${f.name}</a>
            <span class="funder-right">
              <span class="funder-count">${fmt(f.links)}</span>
              <a class="mini-oa-link" href="${buildOpenAlexWorksUrl(ds, "funders.id:" + f.id)}" target="_blank" rel="noopener" title="Read Ghana papers by this funder on OpenAlex">Papers &#8599;</a>
            </span>
          </div>`
          )
          .join("")}
      </div>
      ${samplePapersHtml}
      <a class="btn-oa-block" href="${browseCountryUrl}" target="_blank" rel="noopener">
        Browse ${meta.name} Funded Papers on OpenAlex &#8599;
      </a>
    `;
    document.getElementById("btn-back-list").addEventListener("click", () => {
      state.selectedCountry = null;
      updateAll();
    });
    return;
  }

  // Default: ranked country list
  titleEl.textContent = "Top Funder Countries";
  subEl.textContent = `Ranked by funder–work links (${periodLabel})`;
  searchEl.style.display = "block";

  const rows = Object.keys(ds.countries)
    .map((iso2) => ({
      iso2,
      name: (APP_DATA.country_meta[iso2] || { name: iso2 }).name,
      val: getCountryLinks(ds, iso2),
    }))
    .filter((r) => r.val > 0)
    .sort((a, b) => b.val - a.val);

  const q = state.searchQuery.trim().toLowerCase();
  const filtered = q ? rows.filter((r) => r.name.toLowerCase().includes(q) || r.iso2.toLowerCase().includes(q)) : rows;
  const maxV = rows[0] ? rows[0].val : 1;

  const countryHeader = q ? `<div class="search-section-label">Countries (${fmt(filtered.length)})</div>` : "";
  body.innerHTML = countryHeader + (filtered
    .slice(0, q ? 10 : 60)
    .map((r, idx) => {
      const pct = t.totalLinks ? ((100 * r.val) / t.totalLinks).toFixed(1) : "0.0";
      const barW = Math.max(2, (100 * r.val) / maxV).toFixed(1);
      const cls = r.iso2 === "GH" ? "gh" : r.iso2 === "EU_UNKNOWN" || r.iso2 === "EU" ? "eu" : "";
      return `
        <div class="country-row" data-iso="${r.iso2}">
          <div class="country-rank">${idx + 1}</div>
          <div>
            <div class="country-name">${r.name}</div>
            <div class="country-bar-bg"><div class="country-bar-fill ${cls}" style="width:${barW}%"></div></div>
          </div>
          <div class="country-val">${fmt(r.val)}<span class="country-pct">${pct}%</span></div>
        </div>`;
    })
    .join("") || `<div style="padding:4px 2px 10px;color:var(--ink-subtle);font-size:13px;">No matching countries.</div>`);
  body.innerHTML += renderFunderMatches(ds, q);

  body.querySelectorAll(".funder-hit").forEach((el) => {
    el.addEventListener("click", (e) => {
      if (e.target.closest("a")) return;   // links open OpenAlex; the row opens the country
      state.selectedCountry = el.dataset.iso;
      updateAll();
    });
  });

  body.querySelectorAll(".country-row").forEach((el) => {
    el.addEventListener("click", () => {
      state.selectedCountry = el.dataset.iso;
      updateAll();
    });
  });
}

// Bottom Evidence Charts
function renderLagChart() {
  const rows = APP_DATA.benchmarks.lag;
  const w = 640, h = 300, m = { t: 16, r: 118, b: 34, l: 48 };
  const x = d3.scaleLinear().domain([Y0, Y1]).range([m.l, w - m.r]);
  const y = d3.scaleLinear().domain([0, 60]).range([h - m.b, m.t]);

  const series = [
    { key: "GH_pct_funder", label: "Ghana", color: "#1d4ed8", dash: "" },
    { key: "Global_pct_funder", label: "Global", color: "#059669", dash: "2,3" },
  ];

  const line = (key) =>
    d3.line()
      .x((d) => x(d.year))
      .y((d) => y(d[key]))(rows);

  const svgStr = `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block;" role="img" aria-label="Line chart: share of papers naming at least one funder, Ghana vs global, ${Y0} to ${Y1}">
      <rect x="${x(Y1 - 1) - (x(Y1) - x(Y1 - 1)) / 2}" y="${m.t}" width="${(x(Y1) - x(Y1 - 1)) * 1.5}" height="${h - m.b - m.t}" fill="#f1f5f9" />
      <text x="${(x(Y1 - 1) + x(Y1)) / 2}" y="${m.t + 14}" text-anchor="middle" font-size="12" font-weight="600" fill="#0f172a">Incomplete</text>
      ${[0, 15, 30, 45, 60]
        .map(
          (tick) => `
        <line x1="${m.l}" x2="${w - m.r}" y1="${y(tick)}" y2="${y(tick)}" stroke="#e2e8f0" />
        <text x="${m.l - 8}" y="${y(tick) + 4}" text-anchor="end" font-size="13" fill="#0f172a">${tick}%</text>`
        )
        .join("")}
      ${rows
        .map(
          (r) =>
            `<text x="${x(r.year)}" y="${h - 8}" text-anchor="middle" font-size="13" fill="#0f172a">${r.year}</text>`
        )
        .join("")}
      ${series
        .map((s) => {
          const last = rows[rows.length - 1];
          return `
            <path d="${line(s.key)}" fill="none" stroke="${s.color}" stroke-width="${s.key === "GH_pct_funder" ? 3 : 2.2}" stroke-dasharray="${s.dash}" />
            ${rows
              .map(
                (r) =>
                  `<circle cx="${x(r.year)}" cy="${y(r[s.key])}" r="${s.key === "GH_pct_funder" ? 3.8 : 2.8}" fill="${s.color}"><title>${s.label} ${r.year}: ${r[s.key]}%</title></circle>`
              )
              .join("")}
            <text x="${x(Y1) + 8}" y="${y(last[s.key]) + 4}" font-size="14" font-weight="600" fill="${s.color}">${s.label} ${last[s.key]}%</text>`;
        })
        .join("")}
    </svg>
  `;
  document.getElementById("chart-lag").innerHTML = svgStr;
}

function renderSensitivityTable() {
  const rows = APP_DATA.benchmarks.author_cap;
  document.getElementById("chart-sensitivity").innerHTML = `
    <table class="clean">
      <thead>
        <tr>
          <th>Dataset Slice</th>
          <th class="num">Works</th>
          <th class="num">Funded</th>
          <th class="num">Links</th>
          <th>Origin Split (Domestic / Foreign / Unknown)</th>
        </tr>
      </thead>
      <tbody>
        ${rows
          .map(
            (r) => `
          <tr>
            <td><strong>${r.slice}</strong></td>
            <td class="num">${fmt(r.total_works)}</td>
            <td class="num">${r.pct_with_funder}%</td>
            <td class="num">${fmt(r.total_funder_links)}</td>
            <td>
              <div style="display:flex;height:12px;border-radius:6px;overflow:hidden;margin-bottom:4px;">
                <div style="width:${r.pct_domestic}%;background:#059669;" title="Domestic: ${r.pct_domestic}%"></div>
                <div style="width:${r.pct_foreign}%;background:#1d4ed8;" title="Foreign: ${r.pct_foreign}%"></div>
                <div style="width:${r.pct_unknown_country}%;background:#f59e0b;" title="Unknown: ${r.pct_unknown_country}%"></div>
              </div>
              <div style="font-size:11px;color:var(--ink-muted);">
                <span style="color:#059669;font-weight:700;">${r.pct_domestic}% GH</span> &middot;
                <span style="color:#1d4ed8;font-weight:700;">${r.pct_foreign}% Foreign</span> &middot;
                ${r.pct_unknown_country}% Unknown
              </div>
            </td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function renderHRCSTable() {
  const rows = APP_DATA.benchmarks.hrcs_top;
  const maxN = rows[0] ? rows[0].n_works : 1;
  document.getElementById("chart-hrcs").innerHTML = `
    <table class="clean">
      <thead>
        <tr>
          <th>UK HRCS Health Category (Top 30 Ghana Topics)</th>
          <th class="num">Works</th>
          <th style="width:45%;">Relative Share</th>
        </tr>
      </thead>
      <tbody>
        ${rows
          .map(
            (r) => `
          <tr>
            <td><strong>${r.hrcs_health_category}</strong></td>
            <td class="num">${fmt(r.n_works)}</td>
            <td>
              <div class="meter">
                <div class="meter-track"><div class="meter-fill" style="width:${((100 * r.n_works) / maxN).toFixed(1)}%;background:#1d4ed8;"></div></div>
              </div>
            </td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function renderPapersTab() {
  const ds = getDataset();
  const papers = ds.featured_papers || [];
  const q = (document.getElementById("paper-search").value || "").trim().toLowerCase();
  document.getElementById("papers-heading").textContent = `Featured Papers — ${ds.label}`;
  document.getElementById("btn-explore-openalex").href = buildOpenAlexWorksUrl(ds, "");

  const filtered = q
    ? papers.filter(
        (p) =>
          p.title.toLowerCase().includes(q) ||
          (p.topic || "").toLowerCase().includes(q) ||
          (p.funders || []).join(" ").toLowerCase().includes(q) ||
          String(p.year || "").includes(q)
      )
    : papers;

  document.getElementById("papers-table-wrap").innerHTML = `
    <table class="clean">
      <thead>
        <tr>
          <th style="min-width:280px;">Paper Title (Read on OpenAlex)</th>
          <th class="num">Year</th>
          <th>Primary Topic</th>
          <th>Named Funders</th>
          <th class="num">Citations</th>
          <th>Read</th>
        </tr>
      </thead>
      <tbody>
        ${filtered
          .map((p) => {
            const readUrl = p.oa_url || p.doi;
            return `
            <tr>
              <td>
                <a href="${p.openalex_url}" target="_blank" rel="noopener" style="color:var(--ink);font-weight:600;text-decoration:none;">${p.title}</a>
                ${p.is_oa ? ' <span class="oa-badge">OA</span>' : ""}
              </td>
              <td class="num">${p.year || ""}</td>
              <td style="font-size:12px;color:var(--ink-muted);">${p.topic || ""}</td>
              <td style="font-size:11.5px;color:var(--ink-muted);">${(p.funders || []).length ? p.funders.join("; ") : "<em>None recorded</em>"}</td>
              <td class="num"><strong>${fmt(p.citations)}</strong></td>
              <td style="white-space:nowrap;">
                <a class="mini-oa-link" href="${p.openalex_url}" target="_blank" rel="noopener">OpenAlex &#8599;</a>
                ${readUrl ? ` <a class="mini-oa-link" href="${readUrl}" target="_blank" rel="noopener" style="background:#ecfdf5;color:#065f46;">Full Text &#8599;</a>` : ""}
              </td>
            </tr>`;
          })
          .join("") || `<tr><td colspan="6" style="color:var(--ink-subtle);">No matching papers.</td></tr>`}
      </tbody>
    </table>
  `;
}

function updateAll() {
  document.getElementById("btn-ds-health").classList.toggle("active", state.datasetKey === "health");
  document.getElementById("btn-ds-air").classList.toggle("active", state.datasetKey === "air_climate");
  document.getElementById("btn-all-years").classList.toggle("active", state.year === "all");
  document.getElementById("year-label").textContent = state.year === "all" ? PERIOD : String(state.year);

  renderKPIs();
  updateMap();
  renderInspector();
  renderPapersTab();
}

// Controls
document.querySelectorAll(".seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.datasetKey = btn.dataset.ds;
    if (state.selectedCountry && !getDataset().countries[state.selectedCountry]) {
      state.selectedCountry = null;
    }
    updateAll();
  });
});

document.getElementById("btn-all-years").addEventListener("click", () => {
  stopPlay();
  state.year = "all";
  updateAll();
});

const slider = document.getElementById("year-slider");
slider.addEventListener("input", () => {
  stopPlay();
  state.year = Number(slider.value);
  updateAll();
});

function stopPlay() {
  if (state.playTimer) {
    clearInterval(state.playTimer);
    state.playTimer = null;
    document.getElementById("btn-play").innerHTML = "&#9654; Play";
  }
}

document.getElementById("btn-play").addEventListener("click", () => {
  if (state.playTimer) {
    stopPlay();
    return;
  }
  state.year = state.year === "all" || state.year >= Y1 ? Y0 : state.year + 1;
  slider.value = state.year;
  document.getElementById("btn-play").innerHTML = "&#9724; Stop";
  updateAll();
  state.playTimer = setInterval(() => {
    if (state.year >= Y1) {
      stopPlay();
      return;
    }
    state.year += 1;
    slider.value = state.year;
    updateAll();
  }, 850);
});

document.getElementById("chk-arcs").addEventListener("change", (e) => {
  state.showArcs = e.target.checked;
  updateMap();
});

document.getElementById("btn-eu-unknown").addEventListener("click", () => {
  state.selectedCountry = "EU_UNKNOWN";
  updateAll();
});

document.getElementById("country-search").addEventListener("input", (e) => {
  state.searchQuery = e.target.value;
  renderInspector();
});

document.getElementById("paper-search").addEventListener("input", () => {
  renderPapersTab();
});

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  });
});

// Init bottom charts + load world-atlas TopoJSON
renderLagChart();
renderSensitivityTable();
renderHRCSTable();
renderPapersTab();
renderKPIs();
renderInspector();

fetch("https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json")
  .then((r) => r.json())
  .then((world) => {
    state.worldGeo = topojson.feature(world, world.objects.countries);
    // Remove Antarctica for a cleaner editorial crop
    state.worldGeo.features = state.worldGeo.features.filter((f) => String(f.id) !== "010");
    updateMap();
  })
  .catch(() => {
    document.getElementById("map-stage").insertAdjacentHTML(
      "afterbegin",
      `<div style="padding:14px;background:#fee2e2;color:#991b1b;font-size:13px;">
         Could not load world basemap (requires internet connection to jsDelivr CDN). Country leaderboard and evidence tabs below still work offline.
       </div>`
    );
  });
</script>
</body>
</html>
"""

html = HTML_TEMPLATE
for token, value in TEXT_FIGURES.items():
    html = html.replace(token, value)
leftover = sorted(set(re.findall(r"__[A-Z0-9_]+__", html)) - {"__EMBEDDED_JSON__"})
if leftover:
    raise ValueError(f"Unfilled placeholders in template: {leftover}")
OUT_HTML.write_text(html.replace("__EMBEDDED_JSON__", EMBEDDED_JSON), encoding="utf-8")
print(f"Built {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes)")
