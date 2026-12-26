# Third-Party Components, Data Sources & Attribution

i-CARE GODFirst Edition / Tri-State Grant Matrix is free and open source
under the **GNU General Public License, version 3 (GPL-3.0)** — see
[LICENSE](LICENSE). This file lists the third-party software and data the
platform uses or is designed to use, their licenses, and the attribution
duties that travel with them. Nothing here relicenses third-party work;
each component remains under its own license.

Status key: **Live** = in the published site/API today. **Enterprise/home
tier** = part of the documented self-hosted architecture
(`docs/enterprise/`), not necessarily running in the public deployment.
Verify against the lockfiles/manifests in this repo before redistributing
a build; this list is the attribution record, not a substitute for them.

## Application software

| Component | Role | License | Status | Duties |
|---|---|---|---|---|
| This application | Grant matrix, dashboard, lighthouses, tools | GPL-3.0 | Live | Keep copyright + license notices; derivative works distributed under GPL-3.0 with source available. |
| FastAPI | Enterprise API framework | MIT | Enterprise tier | Retain copyright and permission notice. (Correction to earlier drafts: FastAPI is MIT, not BSD.) |
| Starlette | ASGI toolkit under FastAPI | BSD-3-Clause | Enterprise tier | Retain notice; no endorsement use of contributor names. |
| Uvicorn | ASGI server | BSD-3-Clause | Enterprise tier | Retain notice; no endorsement use. |
| Pydantic | Data validation | MIT | Enterprise tier | Retain notice. |
| SQLAlchemy | Database toolkit/ORM | MIT | Enterprise tier | Retain notice. |
| psycopg | PostgreSQL driver | LGPL-3.0-or-later | Enterprise tier | Keep library replaceable/unmodified or comply with LGPL relinking terms; include license text. |
| Python | Runtime | PSF License | Enterprise tier | Retain PSF notice in redistributions. |
| PostgreSQL | Database | PostgreSQL License (permissive, BSD-style) | Enterprise tier | Retain copyright/license notice. |
| PostGIS | Spatial extension | GPL-2.0-or-later | Enterprise tier | Copyleft: distributing modified PostGIS requires source under GPL; running it unmodified as a separate database server does not relicense this application. |
| MapLibre GL JS | Map rendering (planned map tier) | BSD-3-Clause | Planned | Retain notice; no endorsement use. |
| Caddy | Home-tier reverse proxy / automatic HTTPS | Apache-2.0 | Home tier | Retain notices; include NOTICE file contents if distributed. |
| Cloudflare Workers/Pages runtime | Public hosting/API platform | Cloudflare terms (service, not redistributed code) | Live | No code attribution; service use under Cloudflare's terms. |

The published static site itself ships **no third-party JavaScript or CSS
libraries** today (verified 2026-12-25: all scripts/styles are first-party,
no analytics/tracking). If a library is added, add its row here in the
same change.

## Data sources

| Source | Content | Terms | Attribution duty |
|---|---|---|---|
| Grants.gov / Simpler.Grants.gov | Federal opportunity listings | U.S. federal public data; API terms of use | Cite Grants.gov as source; data is not an eligibility determination — the NOFO controls. |
| U.S. Census Bureau (TIGER/Line, gazetteers, ACS) | Geography, jurisdictions, demographics | Public domain (federal work) | Courtesy citation: "Source: U.S. Census Bureau." TIGER/Line is not a legal boundary determination. |
| FEMA (NFIP/FIRM, hazard data) where used | Flood/hazard context | Public domain (federal work) | Cite FEMA and panel/product identifiers; not a FEMA determination. |
| State agency sites (IN/IL/KY and national lighthouses) | State program pathways, official links | Varies by state; linked, summarized with source | Name the agency and link the official page; summaries never replace the agency notice. |
| OpenStreetMap | Basemap/geodata if the map tier ships | ODbL 1.0 | "© OpenStreetMap contributors" visible on the map; derived databases shared under ODbL (share-alike) with attribution. |
| Natural Earth (if used) | Small-scale basemap | Public domain | Courtesy credit appreciated. |

## Rules that keep this clean

1. **No license laundering.** GPL-3.0 covers this application; it does not
   convert ODbL data, state data, or permissive components into GPL, and
   their notices stay attached.
2. **Attribution travels.** Map attribution, source citations, and
   provenance labels (OBSERVED / DERIVED / SCENARIO / UNAVAILABLE) must
   survive export, print, and API responses.
3. **New dependency = new row.** Adding any library, tile source, font, or
   dataset requires updating this file in the same commit, with its
   license verified from the upstream source — never assumed.
4. **No paid/proprietary lock-in.** Prefer permissive or copyleft
   open-source components the community can inspect, reuse, and self-host.
