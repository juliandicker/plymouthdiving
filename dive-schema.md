# Plymouth Dive Site Database — Field Schema

This document defines the canonical structure for all site entries in `dive-sites.md`. When adding or updating entries, every field must be present. Use the values `not specified` or `—` explicitly where data is unavailable, so the absence of information is always intentional and visible.

---

## Coordinate format

All coordinates stored in **degree-decimal minutes (DDM)**: `DD°MM.mmmN, DDD°MM.mmmW`

Example: `50°19.665N, 004°15.162W`

Where a source provides coordinates in a different format (decimal degrees, degrees-minutes-seconds), convert to DDM before recording and note the original format. Use `coords.py` to convert and to calculate distance between two coordinate pairs.

Coordinates are the highest-risk field in the database — always record the source, and always cross-check against a second source before treating a position as reliable. Where sources disagree by more than 100m, flag as a discrepancy and record both positions.

---

## Site types

- **Wreck** — a discrete shipwreck
- **Reef** — natural rock feature
- **Shore** — shore entry dive (may be reef or wreck)
- **Mixed** — e.g. wreck adjacent to reef, or site with both shore and boat entry options

---

## Template — Wreck

```markdown
### [Site Name]

**Alternative names**: [Previous names, local names, or —]
**Type**: Wreck
**Location**: [Plain English — e.g. "2nm SE of Rame Head, Whitsand Bay"]
**Distance from Plymouth**: [Xnm / in Sound]
**Access**: [e.g. "RIB from Queen Anne's Battery" / "Shore entry from…"]

#### Coordinates

| Source | Coordinates (DDM) | Original format | Role |
|---|---|---|---|
| [PSD / Wrecksite / Admiralty / etc] | DD°MM.mmmN, DDD°MM.mmmW | [DDM / DD / DMS] | Primary |
| [add rows as needed] | DD°MM.mmmN, DDD°MM.mmmW | [DDM / DD / DMS] | Cross-check |

**Canonical position**: DD°MM.mmmN, DDD°MM.mmmW ([source])
**Cross-check distance**: [Xm — consistent ✓ / Xm — discrepancy ⚠️ / single source only]

#### Depth

| Feature | Depth |
|---|---|
| Shallowest feature | Xm |
| Seabed | Xm |
| Key depths | [e.g. deck 22m / stern 34m / prop 36m — or —] |

#### Access and Qualification

| Field | Detail |
|---|---|
| Min BSAC grade | [Ocean Diver / Sports Diver / Dive Leader / Advanced Diver] |
| Recommended grade | [If higher than minimum, state why — or same as min] |
| Additional certs | [e.g. MOD2, overhead environment, deco training — or None] |
| Permissions | [None / Port Control — VHF Ch XX / tel. XXXXX / MoD / etc] |
| Flags | [⚠️ WAR GRAVE / ⚠️ SHIPPING LANE / ⚠️ PERMISSION REQUIRED / None] |

#### Tidal

| Field | Detail |
|---|---|
| Reference port | Plymouth (Devonport) |
| Springs slack | [HW−Xh / HW+Xh / LW−Xh / LW+Xh / any / not specified] |
| Neaps slack | [HW−Xh / HW+Xh / LW−Xh / LW+Xh / any / not specified] |
| Dive window | [±Xh from slack / —] |
| Max stream | [X kts approx / negligible / strong / not specified] |
| Stream notes | [Direction, character, specific hazards — or —] |

> **Notation**: `HW−2h` = 2 hours before HW; `LW+1.5h` = 1.5 hours after LW. Where both HW and LW slacks are usable, list both separated by " and ".

#### Conditions

| Field | Detail |
|---|---|
| Typical visibility | [Poor / Moderate / Good / Excellent / Variable] |
| Exposure | [Sheltered / Semi-exposed / Offshore] |
| Best conditions | [e.g. "neap tides, northerly winds, post-flood tide"] |
| Worst conditions | [e.g. "any S/SW swell; breaks up in any sea state"] |

#### Vessel

| Field | Detail |
|---|---|
| Vessel type | [Cargo steamer / Naval destroyer / Trawler / Barque / Liberty ship / etc] |
| Tonnage | [X GRT / X tons displacement / not specified] |
| Built | [Year, yard, location — or not specified] |
| Dimensions | [Length x beam — or not specified] |
| Sunk | [Date — cause: torpedo / mine / collision / grounding / scuttled] |
| Casualties | [X lost / all saved / ⚠️ WAR GRAVE — X killed] |
| Cargo | [If historically or visually significant — or —] |
| Orientation | [e.g. "upright, N–S, bows north" / "30° list to port" / not specified] |
| Condition | [Intact / Partially intact / Broken / Collapsed] |

#### Description

**History**: [Narrative — 2–5 sentences covering the vessel's life and loss. Include notable details that add context for divers.]

**Features**: [What to look for on the dive — key structures, highlights, distinctive elements.]

**Marine life**: [Key species or communities worth noting — or typical for depth/substrate.]

**Photography**: [Specific notes on subjects, angles, lighting — or —]

#### Hazards

- [Specific hazard 1]
- [Specific hazard 2]
- [Add as needed; always include at least one entry — if genuinely no unusual hazards, state "No hazards beyond standard open-water diving"]

#### Sources and Data Quality

| Field | Detail |
|---|---|
| Sources | [Name — URL, one per line] |
| Depth cross-check | [Consistent ✓ / Discrepancy: [detail] ⚠️ / Single source only] |
| Data confidence | [High / Medium / Low / Unverified] |
| Last verified | [Month Year / not verified] |
```

---

## Template — Reef / Shore

Identical to the Wreck template except the **Vessel** block is replaced with the **Site Character** block below. All other blocks (header, depth, access/qualification, tidal, conditions, description, hazards, sources) are identical.

```markdown
#### Site Character

| Field | Detail |
|---|---|
| Substrate | [e.g. Limestone / Slate / Granite / Mixed / Sand and rock] |
| Topography | [e.g. Pinnacles / Wall / Gullies / Flat reef / Boulders] |
| Key features | [e.g. "Sheer west-facing wall dropping to 40m; swimthrough at 18m"] |
```

---

## Data confidence levels

| Level | Meaning |
|---|---|
| **High** | Key fields (coordinates, depth, tidal) confirmed across two or more independent sources |
| **Medium** | Primary source reliable; one or more fields from single source only |
| **Low** | Single source; or source is community-reported without expert validation |
| **Unverified** | Data recorded as found; not cross-checked; treat with caution in planning |

---

## Flags reference

Use these consistently in the **Flags** field and in hazard text:

| Flag | When to use |
|---|---|
| ⚠️ WAR GRAVE | Any wreck where crew were killed in action and the wreck has not been formally delisted. Always include in Casualties field and Hazards. |
| ⚠️ SHIPPING LANE | Site in or adjacent to a commercial or naval vessel route. Mandatory DSMB; consider Port Control notification. |
| ⚠️ PERMISSION REQUIRED | Any site requiring prior approval before diving. Always include contact details. |
| ⚠️ DEPTH WARNING | Site where planned depth is routinely exceeded by inattentive divers — e.g. walls, wrecks with deep sections |

---

## Tidal notation reference

| Expression | Meaning |
|---|---|
| `HW−2h` | 2 hours before high water |
| `HW+2.5h` | 2.5 hours after high water |
| `LW+1h` | 1 hour after low water |
| `any` | No significant tidal stream; dive at any state of tide |
| `not specified` | Tidal data not available for this site |

Where slack timing differs between springs and neaps, **always record both** separately. Do not average them or record only springs. If neap data is unavailable, record `not specified` — never leave the field blank.

---

## Notes on the description block

**History** (wrecks): Cover the vessel's origin, its loss, and any notable post-sinking details (discovery, salvage, first dive). Include tonnage, builder, and date of loss if known. Flag war grave status here as well as in the vessel table.

**History** (reefs/shore): Describe the geological character and any notable features of the site. Include any relevant local history (e.g. known salvage, historical anchorage).

**Features**: Write from the diver's perspective — what they'll actually see and do. Avoid repeating the vessel table verbatim; add experiential context.

**Marine life**: Be specific where possible. "Good fish life" is not useful; "all six UK wrasse species, regular John Dory, cup corals on shaded faces" is.

---

*Schema version: 1.1 — May 2026*
