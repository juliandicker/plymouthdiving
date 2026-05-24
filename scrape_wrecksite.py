#!/usr/bin/env python3
"""
scrape_wrecksite.py
-------------------
Fetches wreck data from Wrecksite.eu for all wrecks in the Plymouth dive site
database, using known wreck IDs (no search/AJAX required).

Usage:
    python scrape_wrecksite.py                  # fetch all wrecks, print summary
    python scrape_wrecksite.py --wreck "Foyle"  # fetch a single wreck by name
    python scrape_wrecksite.py --output json    # write results to wrecksite_data.json
    python scrape_wrecksite.py --check-depths   # compare Wrecksite depths to DB values

Requirements:
    pip install requests beautifulsoup4

Note: Wrecksite positions are paywalled (UK Hydro member). This script extracts
all freely available fields: vessel details, loss date, casualties, depth,
and any coordinates mentioned in free-text history entries.
"""

import re
import json
import time
import argparse
import sys
from dataclasses import dataclass, field, asdict
from typing import Optional

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Missing dependencies. Run: pip install requests beautifulsoup4")
    sys.exit(1)


# ── Wreck registry ────────────────────────────────────────────────────────────

WRECKS = {
    "SS Persier":           574,
    "SS Rosehill":          77416,
    "HMS Scylla":           4783,
    "James Eagan Layne":    544,
    "HMT Elk":              534,
    "SS Skaala":            78094,
    "SS Totnes Castle":     1723,
    "SS Maine":             555,
    "HMS Foyle":            538,
    "SS Oregon":            77855,
    "SS Ambassador":        78138,
    "SS Charlwood":         77632,
    "SS East Point":        77284,
    "SS Yewforest":         77309,
    "SS Birgitte":          77310,
    "SS Lab":               9973,
    "HMS Ullswater":        136468,
}

BASE_URL = "https://www.wrecksite.eu/wreck.aspx?{}"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-GB,en;q=0.9",
}
DELAY_SECONDS = 1.5  # polite delay between requests


# ── Data model ────────────────────────────────────────────────────────────────

@dataclass
class WreckData:
    name: str
    wrecksite_id: int
    url: str
    # Vessel details
    tonnage_grt: Optional[str] = None
    built: Optional[str] = None
    vessel_type: Optional[str] = None
    propulsion: Optional[str] = None
    material: Optional[str] = None
    dimensions: Optional[str] = None
    builder: Optional[str] = None
    nationality: Optional[str] = None
    # Loss
    date_lost: Optional[str] = None
    cause_lost: Optional[str] = None
    casualties: Optional[str] = None
    # Wreck
    depth_max_m: Optional[str] = None
    depth_min_m: Optional[str] = None
    orientation_deg: Optional[str] = None
    war_grave: bool = False
    # Free-text coordinates found in history/description
    free_coords: list = field(default_factory=list)
    # Raw history text (for manual review)
    history_text: str = ""
    # Fetch status
    fetch_ok: bool = False
    error: Optional[str] = None


# ── Scraping ──────────────────────────────────────────────────────────────────

# DDM coordinate pattern: 50°17.092N, 003°58.119W (or variations)
COORD_RE = re.compile(
    r'\d{1,2}°\d{2}\.\d+[NS][,\s]+\d{1,3}°\d{2}\.\d+[EW]'
)

def fetch_wreck(name: str, wreck_id: int, session: requests.Session) -> WreckData:
    url = BASE_URL.format(wreck_id)
    result = WreckData(name=name, wrecksite_id=wreck_id, url=url)

    try:
        resp = session.get(url, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        result.error = str(e)
        return result

    soup = BeautifulSoup(resp.text, "html.parser")
    text = soup.get_text(separator=" ", strip=True)

    # ── Parse structured detail rows ──────────────────────────────────────
    # Wrecksite renders data in paired label/value spans or table cells.
    # The page structure uses <b> labels followed by values, or plain text rows.

    def find_value(label_text: str) -> Optional[str]:
        """Find a value following a bold label in the page text."""
        pattern = re.compile(
            rf'{re.escape(label_text)}\s*:?\s*([^\n<>]+)',
            re.IGNORECASE
        )
        m = pattern.search(text)
        return m.group(1).strip() if m else None

    result.tonnage_grt    = find_value("tonnage")
    result.built          = find_value("date built")
    result.vessel_type    = find_value("type")
    result.propulsion     = find_value("propulsion")
    result.material       = find_value("material")
    result.dimensions     = find_value("dimensions")
    result.nationality    = find_value("nationality")
    result.date_lost      = find_value("date lost")
    result.cause_lost     = find_value("cause lost")
    result.orientation_deg = find_value("orientation")

    # Builder — appears as standalone text following "builder:"
    builder_m = re.search(r'builder\s*:?\s*\n?\s*(.+?)(?:\n|engine by)', text, re.IGNORECASE)
    if builder_m:
        result.builder = builder_m.group(1).strip()

    # Casualties — "† max.N" format
    cas_m = re.search(r'casualties\s*:?\s*(†\s*(?:max\.)?\d+|0|\d+)', text, re.IGNORECASE)
    if cas_m:
        result.casualties = cas_m.group(1).strip()

    # Depth — "depth: N max. / N min. (m)"
    depth_m = re.search(
        r'depth\s*:?\s*([\d.]+)\s*max\.\s*/\s*([\d.]+)\s*min',
        text, re.IGNORECASE
    )
    if depth_m:
        result.depth_max_m = depth_m.group(1)
        result.depth_min_m = depth_m.group(2)

    # War grave flag
    result.war_grave = bool(re.search(r'war\s*grave', text, re.IGNORECASE))

    # ── History / free-text section ────────────────────────────────────────
    # Extract text from any element with class containing 'history' or 'update'
    history_divs = soup.find_all(
        lambda tag: tag.name in ('div', 'p', 'td') and
        any(c in (tag.get('class') or []) for c in ['history', 'update', 'wrecktoday'])
    )
    history_text = " ".join(d.get_text(separator=" ", strip=True) for d in history_divs)

    # Also grab paragraphs that look like history entries (contain dates or location refs)
    if not history_text:
        # Fall back: get all paragraph text that mentions years or compass bearings
        paras = [p.get_text(separator=" ", strip=True) for p in soup.find_all('p')]
        history_text = " | ".join(p for p in paras if re.search(r'\b1[89]\d{2}\b', p))

    result.history_text = history_text[:2000]  # cap at 2000 chars

    # ── Free-text coordinates ─────────────────────────────────────────────
    result.free_coords = COORD_RE.findall(resp.text)

    result.fetch_ok = True
    return result


def scrape_all(names: Optional[list] = None, delay: float = DELAY_SECONDS) -> list[WreckData]:
    target = {k: v for k, v in WRECKS.items() if not names or k in names}
    results = []

    with requests.Session() as session:
        for i, (name, wid) in enumerate(target.items()):
            print(f"  [{i+1}/{len(target)}] {name} (ID {wid})...", end=" ", flush=True)
            data = fetch_wreck(name, wid, session)
            if data.fetch_ok:
                print(f"✓  depth {data.depth_max_m}/{data.depth_min_m}m  "
                      f"{'WAR GRAVE ' if data.war_grave else ''}"
                      f"{len(data.free_coords)} coord(s) in text")
            else:
                print(f"✗  {data.error}")
            results.append(data)
            if i < len(target) - 1:
                time.sleep(delay)

    return results


# ── Output formatters ─────────────────────────────────────────────────────────

def print_summary(results: list[WreckData]):
    print("\n" + "="*70)
    print(f"{'Wreck':<28} {'ID':>7}  {'Depth max':>9}  {'Tonnage':>10}  {'Date lost':<12}")
    print("-"*70)
    for r in results:
        print(f"{r.name:<28} {r.wrecksite_id:>7}  "
              f"{(r.depth_max_m or '?') + 'm':>9}  "
              f"{(r.tonnage_grt or '?'):>10}  "
              f"{r.date_lost or '?':<12}")
    ok = sum(1 for r in results if r.fetch_ok)
    print(f"\nFetched {ok}/{len(results)} successfully")


def print_depth_comparison(results: list[WreckData]):
    """Compare Wrecksite depths against known DB values."""
    # DB seabed depths from dive-sites.md (approximate, for comparison)
    db_depths = {
        "SS Persier": 27, "SS Rosehill": 30, "HMS Scylla": 23,
        "James Eagan Layne": 24, "HMT Elk": 30, "SS Skaala": 47,
        "SS Totnes Castle": 43, "SS Maine": 37, "HMS Foyle": 51,
        "SS Oregon": 35, "SS Ambassador": 50, "SS Charlwood": 63,
        "SS East Point": 68, "SS Yewforest": 68, "SS Birgitte": 69,
        "SS Lab": 70, "HMS Ullswater": 67,
    }
    print("\nDepth comparison (DB vs Wrecksite max):")
    print(f"{'Wreck':<28} {'DB (m)':>7}  {'WS max (m)':>10}  {'Delta':>7}  Status")
    print("-"*65)
    for r in results:
        if not r.fetch_ok or not r.depth_max_m:
            continue
        db = db_depths.get(r.name)
        ws = float(r.depth_max_m)
        if db:
            delta = ws - db
            flag = "⚠️" if abs(delta) > 2 else "✓"
            print(f"{r.name:<28} {db:>7}  {ws:>10.1f}  {delta:>+7.1f}  {flag}")


def write_json(results: list[WreckData], path: str = "wrecksite_data.json"):
    data = [asdict(r) for r in results]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Written to {path}")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Scrape Wrecksite.eu for Plymouth dive site data")
    parser.add_argument("--wreck", help="Fetch a single wreck by name (partial match OK)")
    parser.add_argument("--output", choices=["json", "summary", "depths"],
                        default="summary", help="Output format (default: summary)")
    parser.add_argument("--delay", type=float, default=DELAY_SECONDS,
                        help=f"Delay between requests in seconds (default: {DELAY_SECONDS})")
    args = parser.parse_args()

    names = None
    if args.wreck:
        names = [k for k in WRECKS if args.wreck.lower() in k.lower()]
        if not names:
            print(f"No wreck matching '{args.wreck}'. Available:\n  " +
                  "\n  ".join(WRECKS.keys()))
            sys.exit(1)
        print(f"Fetching: {names}")

    print(f"Fetching {len(names or WRECKS)} wrecks from Wrecksite.eu...")
    results = scrape_all(names=names, delay=args.delay)

    if args.output == "json":
        write_json(results)
    elif args.output == "depths":
        print_depth_comparison(results)
    else:
        print_summary(results)


if __name__ == "__main__":
    main()
