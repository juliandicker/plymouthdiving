# Plymouth Dive Site Database

A structured database of dive sites in Plymouth Sound and surrounding waters —
Whitsand Bay, Rame Head, Eddystone, Salcombe/Bolt Head approaches, and offshore
sites to approximately 70m.

---

## Files

| File | Purpose |
|---|---|
| `dive-sites.md` | The database — all site entries |
| `dive-schema.md` | Field definitions and entry template |
| `data-gaps.md` | Outstanding research tasks |
| `divernet-wreck-tours.md` | Notes from Divernet wreck tour articles |
| `coords.py` | Coordinate conversion and cross-check tool |
| `fetch_pages.py` | Playwright scraper — downloads PDFs and images |
| `scrape_wrecksite.py` | Wrecksite.eu data fetcher |
| `divernet-urls.txt` | 166 Divernet wreck tour article URLs |
| `wrecksite-urls.txt` | 17 Wrecksite.eu wreck page URLs |
| `new-sources-urls.txt` | 5 listing/directory sites not yet scraped |

---

## Workflow

### 1. Download pages for offline research

`fetch_pages.py` uses a headless browser to render JavaScript-heavy sites,
saving each page as a PDF and downloading content images.

**First-time setup:**

```
pip install playwright
playwright install chromium
```

**Run:**

```
python fetch_pages.py --site divernet
python fetch_pages.py --site wrecksite
python fetch_pages.py --site generic --urls new-sources-urls.txt
```

Output lands in:
- `pdfs/{site}/` — one PDF per page
- `images/{site}/{slug}/` — content images for each page

Options:

| Flag | Default | Effect |
|---|---|---|
| `--site` | `generic` | Site config: `divernet`, `wrecksite`, or `generic` |
| `--urls` | site default | Override the URL list file |
| `--delay` | `2` | Seconds between requests |

Example — scrape a one-off URL list:

```
python fetch_pages.py --site divernet --urls my-subset.txt
```

URL list files: one URL per line; lines starting with `#` are ignored.

---

### 2. Cross-check Wrecksite.eu data

`scrape_wrecksite.py` fetches structured wreck data (tonnage, dimensions, depth,
loss date) for the 17 wrecks in the database using their known Wrecksite IDs.
Does not require Playwright.

```
pip install requests beautifulsoup4

python scrape_wrecksite.py                   # print summary table
python scrape_wrecksite.py --output depths   # compare depths against DB values
python scrape_wrecksite.py --output json     # write wrecksite_data.json
python scrape_wrecksite.py --wreck "Foyle"   # single wreck (partial name match)
```

---

### 3. Validate coordinates

`coords.py` converts between coordinate formats and checks two sources agree
within 100m.

**Convert a single position:**

```
python coords.py "50°17.092N, 003°58.119W"
python coords.py "50.28487 N, -3.96865 W"
python coords.py "50 17 5.52 N, 003 58 7.14 W"
```

**Compare two sources and get a database-ready table:**

```
python coords.py "50°17.092N, 003°58.119W" "50°17.105N, 003°58.134W" --names PSD Wrecksite
```

Accepted formats: decimal degrees (DD), degree-decimal minutes (DDM),
degrees-minutes-seconds (DMS). Output is always DDM.

---

## Adding a new site entry

1. Use the template in `dive-schema.md`.
2. Record every field — use `not specified` or `—` rather than omitting fields.
3. Coordinates must be DDM. Run `coords.py` to convert and cross-check.
4. Mark the source for every data point.
5. Remove resolved items from `data-gaps.md`.
