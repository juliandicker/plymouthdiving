# Plymouth Dive Site Database — Data Gaps

This document tracks outstanding research tasks for the database. Update it whenever a gap is resolved — remove the item or mark it complete. Do not leave resolved gaps listed as outstanding.

Gaps are organised by category. Within each category, items are roughly prioritised — higher items have more impact on database completeness or data confidence.

---

## 1. Sources Not Yet Scraped

These sites are JavaScript-rendered and could not be fetched with standard web tools. Require Chrome browser tools to access.

| Source | URL | Value |
|---|---|---|
| Plymouth Diving Centre | https://plymouthdivingcentre.co.uk/go-diving/dive-sites-wrecks-reefs-shore-dives-plymouth-east-cornwall-southwest-devon | Operator-maintained; may add East Cornwall sites not in PSD |
| GoodDive.com — Plymouth | https://www.gooddive.com/uk-diving/plymouth-diving.htm | Community dive reports; conditions and diver notes (low-trust but useful for corroboration) |
| Aquanauts | https://www.aquanauts.co.uk/blogs/news/where-to-go-scuba-diving-in-around-plymouth | Local dive centre guide |
| Dive Site Directory — Plymouth | https://www.divesitedirectory.co.uk/uk_england_south_west_plymouth.html | Reviews and additional sites |

**Note**: SHIPS Project sportwrecks page processed May 2026 via sportwrecks-html.pdf ✓

---

## 2. Wreck Databases Not Yet Queried

### Wrecksite.eu
Queried May 2026 for most wrecks in the database ✓. Remaining gaps:

| Site | Gap | Note |
|---|---|---|
| Unknown WWI Wreck ("Not the Stockforce") | No Wrecksite entry found | Identity unresolved — no Wrecksite record to query |
| HMT Elk | Coordinate discrepancy (1,222m) unresolved | PSD 50°18.432N more recent and likely accurate; Wrecksite free text 50°17.800N is 1981 rediscovery position |
| HMS Foyle | Depth discrepancy unresolved | Wrecksite 46m vs PSD 51m; SHIPS confirms 46m — PSD figure may be anomalous |

### Naval-History.net
Not yet queried for any site. Priority sites:

| Site | Value |
|---|---|
| HMS Foyle | Full crew list, loss circumstances |
| HMS Ullswater | War grave — full crew list, official loss record |

### Sunderland Ships
Not yet queried. Priority sites:

| Site | Value |
|---|---|
| SS Rosehill | Built at Sunderland (Austin & Son) — yard records, dimensions |
| SS Charlwood | Built by Doxford, Sunderland — yard records |
| SS East Point | Built by J.L. Thompson, Sunderland — yard records |

---

## 3. Sites Not Yet Added to Database

### From Submerged Productions (pre-existing)
Fetch each Submerged page, then cross-reference against other sources before adding.

| Site name | Notes |
|---|---|
| Blesk | Submerged only |
| Cantabria | Submerged only |
| HMS Coronation | Submerged only; naval wreck — also check Naval-History.net; SHIPS: "Off Penlee Point, 5–18m, diving restricted" |
| Deventure | Submerged only |
| Dimitrios | Submerged only |
| Empire Harry | Submerged only |
| Fylrix | Submerged only; SHIPS: "Jennycliff Bay, beached, 5m" |
| Glen Strathallen | Submerged only; SHIPS: "Shagstone, scuttled, 12m" (note: SHIPS spells "Strathallan") |
| Halloween | Submerged only |
| Herzogin Cecillie | Submerged only |
| Hiogo | Submerged only; SHIPS: "Eddystone, wrecked, 12–18m" |
| Jebba | Submerged only |
| Liberta | Submerged only |
| Louis Shied | Submerged only |
| Medoc | Submerged only; SHIPS: "Off Rame Head, torpedoed, 53m" |
| Nepaul | Submerged only; SHIPS: "Shagstone, wrecked, 5m" |
| Plymouth Breakwater | Submerged only |
| Poulmic | Submerged only; SHIPS: "South of Breakwater, mined, 14m" |
| Prawle Point | Submerged only |
| Ramillies | Submerged only; naval wreck — also check Naval-History.net |
| Riversdale | Submerged only |
| Soudan | Submerged only |
| Sunderland Flying Boats | Submerged only; aircraft wrecks |
| Vectis | Submerged only; SHIPS: "Andurn Point, wrecked, 0–5m" |
| Viking Princess | Submerged only; SHIPS: "Off Hilsea Point, foundered, 25m" |
| Yvonne | Submerged only; SHIPS: "Breakwater, wrecked, 9m" |

### From SHIPS Project (identified May 2026 — not in Submerged list)
These sites appear in the SHIPS Project sport diving wreck list but are not yet in the database or the Submerged list above. Research each before adding.

| Site name | SHIPS description | Depth | Notes |
|---|---|---|---|
| A7 | Submarine, 1914 | 37m | West of Rame; **diving restricted** |
| Abelard | Armed trawler, 1916 | 5m | Breakwater, wrecked |
| Ajax | Paddle steamship, 1854 | 5m | Mewstone, wrecked |
| Constance | Steam cargo ship, 1888 | 12m | Shagstone, wrecked |
| Encourage | Brixham trawler, 1940 | 15m | South of Breakwater, mined |
| Firewater | Harbour launch, 1990 | 5m | Cattewater; **diving restricted** |
| Hopper Barge No. 42 | Hopper barge, 1913 | 12m | Breakwater, wrecked |
| Kingston Alalite | Armed trawler, 1940 | 15m | Western shipping channel, mined |
| Marie | Steamship, 1895 | 40m | Bigbury Bay, foundered — near Oregon/Totnes Castle area |
| Mewstone Cannon Site | Armed merchantman, 1750s | 5–15m | Mewstone, wrecked |
| Rame Barge / Leen | Barge, 1905? | 33m | West of Rame, unknown cause |
| Rothesay | Steamship, 1877 | 0–5m | Between Mewstone and Shagstone |
| Stoke Barge | Barge, date unknown | 42m | Off Stoke Point |
| Tavy | Pilot vessel, 1995 | 7m | Breakwater Fort, scuttled |
| Taxiarchos | Brig, 1843 | 5m | Rame Head, wrecked |
| Unicorn | Steamship, 1923 | 53m | Off Rame Head, foundered |
| W. Woollven | Pilot vessel, 1925 | 46m | Off Rame Head, foundered |

---

## 4. Existing Entries Requiring Schema Update

All entries reformatted to `dive-schema.md` in May 2026 ✓ — no outstanding schema issues.

---

## 5. Field-Level Gaps in Existing Entries

| Site | Missing field | Action |
|---|---|---|
| SS Maine | Wrecksite coordinates | Paywalled; Divernet position now canonical ✓ |
| SS Maine | Neaps tidal timing | Resolved May 2026: "throughout tide with shotline from RIB" ✓ |
| HMT Elk | Confirmed seabed depth | Three conflicting values (24–35m); PSD 30m most likely — query local operators or NavCan |
| HMT Elk | Coordinate resolution | 1,222m discrepancy between PSD and 1981 rediscovery position; PSD preferred pending confirmation |
| HMS Foyle | Confirmed seabed depth | Wrecksite 46m vs PSD 51m; SHIPS confirms 46m; PSD figure may be from a different part of site |
| HMS Foyle | Naval-History.net crew/loss record | Not yet queried |
| HMS Ullswater | Naval-History.net crew/loss record | Not yet queried |
| SS Oregon | Springs/neaps tidal timing | Resolved May 2026: Tour 31 confirms "2h after HW and LW Plymouth; neaps manageable throughout" ✓ |
| Hatt Rock | Tidal timing detail | Minimal data — no Divernet or Wrecksite entry found |
| Stoke Point | Coordinates (precise) | Approximate only |
| Plymouth Drop Off | Coordinates | Approximate line only |
| All Inner Patch wrecks | Neaps tidal timing | Springs-referenced only; no Divernet coverage found |
| All Salcombe reefs | Full tidal detail | Summary only; individual site timings needed |
| SS Maine | Builder confirmed | "D&W Henderson, Glasgow" — check Lloyd's Register for full yard details |

---

*Last updated: May 2026 (cross-referencing pass: Wrecksite.eu, Divernet PDF series, SHIPS Project, GoodDive.com)*
