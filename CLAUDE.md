# Plymouth Dive Site — Web UI Project

## Purpose

Build and maintain a web application for searching, filtering, and exploring
the Plymouth dive site database. The app is hosted on Azure Static Web Apps
(no server, no backend except an Azure Function for tidal data).

---

## Folder Ownership

This repo is shared between two Claude projects with distinct responsibilities.
Respect the boundary strictly.

| Path | Owner | Notes |
|---|---|---|
| `dive-sites.md` | Cowork (database project) | Read-only — never modify |
| `dive-schema.md` | Cowork (database project) | Read-only — reference for data structure |
| `data-gaps.md` | Cowork (database project) | Read-only |
| `coords.py` | Cowork (database project) | Read-only |
| `images/` | Shared | Cowork adds images; web app reads them |
| `pdfs/` | Cowork (database project) | Not deployed; add to .gitignore |
| `web/` | This project | All web app source lives here |
| `CLAUDE.md` | This project | Repo-level instructions |
| `.gitignore` | This project | Maintain here |

---

## Data Source

The database is `dive-sites.md` at the repo root. It is structured markdown —
each site is a level-2 heading followed by a table of fields. Refer to
`dive-schema.md` for the full field list and expected values.

When parsing `dive-sites.md`, read it at startup and treat it as static input.
Do not fetch it from a URL in production — it is bundled with the app at
build/deploy time.

---

## Tech Stack

- **Vanilla HTML/CSS/JavaScript** — no framework, no build step
- **Azure Static Web Apps** — hosting and deployment from this GitHub repo
- **Azure Functions** (in `web/api/`) — serverless proxy for tidal API
- **Open-Meteo** — weather data (free, no API key, call directly from client JS)
- **Leaflet.js** (CDN) — map view
- **No npm, no bundler** — keep it simple; all dependencies via CDN

---

## Features

Build incrementally in this order:

1. **Parse and display** — read `dive-sites.md`, render all sites as cards or
   table rows
2. **Search** — full-text search across site name, type, and description
3. **Filters** — by site type (wreck/reef/shore), depth range, skill level,
   tidal dependency
4. **Site detail view** — expand a site to show all fields, images, and
   coordinates
5. **Map view** — plot all sites on a Leaflet map; click to open detail
6. **Weather** — current conditions at Plymouth (Open-Meteo; lat/lon of
   Plymouth Sound)
7. **Tides** — tidal curve for Plymouth Devonport via Azure Function proxy
   (see below)

---

## Tidal Data

Use the UKHO Admiralty API via an Azure Function in `web/api/tides/`. The
Function holds the API key server-side; the client calls `/api/tides` with a
date parameter.

Standard port: **Plymouth (Devonport)**, station ID to confirm from Admiralty
API documentation.

If the Admiralty API is not yet set up, implement client-side harmonic tidal
prediction using Plymouth Devonport's published harmonic constituents as a
fallback.

---

## Deployment

- **Azure Static Web Apps** — free tier
- App root: `web/`
- API root: `web/api/`
- `images/` at repo root should be accessible from the app — configure the
  Static Web Apps `staticwebapp.config.json` to serve from repo root, or
  symlink/copy images into `web/` at deploy time
- `pdfs/` must be excluded from deployment (large files, research only)

---

## Development Principles

- Read `dive-sites.md` before writing any parser — understand the actual
  structure before assuming it
- Propose architecture before writing code on any new feature
- Keep all JS in vanilla ES6 modules; no transpilation
- Mobile-friendly layout — divers will use this on a phone at a dive site
- Offline-capable for the core database view (images and API calls may
  require connectivity)
