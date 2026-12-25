# Tri-State Grant Matrix — Enterprise / National Expansion Research

**Directive:** Anthony Tucker, 2026-12-25 — enterprise-grade, zero-dollar, every community equal capability, GodFirst principles, AI governance.
**Accessed:** 2026-12-25 for every source below. Every number is copied from a fetched page cited inline. Where an official page fetched in this pass did not state a figure, this file writes **UNAVAILABLE** rather than guessing. Secondary sources are labeled as such and never presented as official.
**Scope note:** Research only. Nothing was pushed; the Grant Matrix repo was not touched.

---

## Executive verdict (zero-dollar feasibility)

A national, static-first Grant Matrix can run at $0 on Cloudflare Free **if** dynamic work is kept out of the request path: precompute jurisdiction/grant snapshots in GitHub Actions (free on a public repo, standard runners), publish static JSON/HTML to Pages, and use a Worker/D1 only as a thin read API. The ceilings that bind first are **not** bandwidth or storage — they are (1) Workers Free 100,000 requests/day + 10 ms CPU per invocation, (2) D1 100,000 rows written/day if daily imports write row-by-row into D1, and (3) KV 1,000 writes/day if KV is misused as an import store. Pages file limits (20,000 files, 25 MiB/file) bind if one HTML file per jurisdiction is generated naively. R2 is the one product that **bills past its free tier instead of blocking**, and Anthony's standing decision (2026-12-23) keeps R2 off — design must not depend on it.

---

## 1. Cloudflare free tier

### 1.1 Workers Free
Source: https://developers.cloudflare.com/workers/platform/limits/ (accessed 2026-12-25)

- Requests: **100,000/day** (account-level), resetting at midnight UTC; exceeding returns Error 1027.
- CPU time: **10 ms** per HTTP request and per Cron Trigger. Waiting on `fetch()`, KV, or database queries does **not** count toward CPU time. Cloudflare states the average Worker uses approximately **2.2 ms** per request; heavier workloads (auth, SSR, large payload parsing) typically use **10–20 ms** — i.e. already over the Free ceiling.
- Memory: **128 MB** per isolate. Subrequests: **50/request**. Simultaneous outgoing connections: **6**.
- Workers per account: **100**. Cron Triggers per account: **5**. Static asset files per Worker version: **20,000**; individual file **25 MiB**. Worker size **64 MiB** uncompressed. Request body on Free plan: **100 MB**.

### 1.2 Pages Free
Source: https://developers.cloudflare.com/pages/platform/limits (accessed 2026-12-25; page updated 2026-11-28)

- Builds: **500 builds/month**, **1 build at a time**, builds time out after **20 minutes**; concurrent builds counted per account.
- Projects ("sites"): **100 projects per account**, "not routinely increased."
- Files per site: **20,000** on Free. Maximum single file: **25 MiB**.
- Custom domains: **100 per project** on Free.
- Deployment retention: **30 days**; **100 most recent** deployments plus current production always kept.
- Pages Functions requests **count toward the Workers plan request quota and CPU limits** (same 100,000/day + 10 ms pool).
- Redirects: **2,000 static + 100 dynamic** (2,100 total). Header rules: **100**.
- **Bandwidth / static request metering: UNAVAILABLE on the official Pages limits page fetched.** Secondary guides checked in this pass describe static asset requests/bandwidth as free/unlimited, but that claim was not verified on an official Cloudflare page in this pass and must be re-verified on Cloudflare's pricing/plans page before it is relied on in a public claim. Design implication either way: static-first is still the cheapest path; do not publish an "unlimited bandwidth" claim until verified from Cloudflare directly.

### 1.3 D1 (Workers Free)
Sources: https://developers.cloudflare.com/d1/platform/pricing (accessed 2026-12-25; updated 2026-10-30); D1 limits via search result https://developers.cloudflare.com:2096/d1/platform/limits/ (accessed 2026-12-25)

- Rows read: **5 million/day**. Rows written: **100,000/day**. Storage: **5 GB total**. Databases: **10**.
- Free daily limits reset at **00:00 UTC**. Exceeding daily read/write limits: queries fail with errors until reset; exceeding storage: inserts/DDL blocked until data deleted. No egress/throughput charges.
- Rows read = rows **scanned**, not rows returned; unindexed filters scan. Indexes add an extra written row per indexed-column write.
- Maximum database size: **500 MB (Free)** / 10 GB (Paid); maximum storage per account **5 GB (Free)**; queries per Worker invocation **50 (Free)**; Time Travel **7 days (Free)** — per D1 limits page in search results.

### 1.4 Workers KV (Free) — relevant as cache, dangerous as import store
Source: https://developers.cloudflare.com/kv/platform/pricing (accessed 2026-12-25; updated 2026-11-24)

- Keys read: **100,000/day**. Keys written: **1,000/day**. Keys deleted: **1,000/day**. List requests: **1,000/day**. Stored data: **1 GB**. Namespaces: **1,000**.
- Daily limits reset **00:00 UTC**; exceeding a limit makes further operations of that type fail with an error.
- Key size **512 bytes**, value size **25 MiB**, writes to same key **1/second** (KV limits page, search result).

### 1.5 R2 — relevant, but excluded by standing decision
Source: https://developers.cloudflare.com/r2/pricing/ (accessed 2026-12-25; page updated 2026-12-15)

- Free tier monthly: **10 GB-month** storage, **1 million** Class A operations, **10 million** Class B operations, egress **free**.
- Past free tier it **bills** (Standard storage shown as **$0.0185/GB-month** on the fetched page, with a note that the increase applies 2027-01-01 for new subscriptions and 2027-03-15 for existing pay-as-you-go; Class A **$4.50/million**, Class B **$0.36/million**).
- **Project rule:** R2 and Zero Trust Access stay OFF (Anthony, 2026-12-23; no payment method for free tiers). Do not architect national snapshots, PMTiles, or backups onto R2 without his explicit override. Use Pages static assets (≤25 MiB/file), GitHub releases/repo artifacts, or Google Drive for large deliverables per standing practice.

### 1.6 Which ceiling binds first? (static site + read API + daily snapshot imports)

Ranked for the stated architecture:

1. **Workers CPU 10 ms + 100,000 requests/day (binds first for the read API).** Any per-request JSON serialization of large result sets, auth, or SSR risks the 10 ms wall (Cloudflare's own 10–20 ms "heavier workload" range). Mitigation: serve precomputed static JSON from Pages; Worker only does tiny indexed lookups or is omitted entirely. Cache aggressively; every Pages Function call spends from the same 100,000/day pool.
2. **D1 rows written 100,000/day (binds first for daily imports done wrong).** A national jurisdiction refresh (tens of thousands of places/subdivisions — see §2) plus grant rows plus index write amplification can consume the whole day's write budget in one import, and DDL/index creation also counts. Mitigation: import in GitHub Actions, publish static snapshot files; if D1 is used, write only **deltas**, batch, and schedule imports after 00:00 UTC reset with headroom reserved for the live site. Never full-reload D1 daily.
3. **KV writes 1,000/day** — binds immediately if used per-jurisdiction or per-grant. KV is for a handful of config/feature-flag keys only.
4. **Pages 20,000 files/site + 25 MiB/file** — binds if generating one page/file per place/subdivision nationally. Mitigation: shard data as compressed JSON by state/county, client-side routing, one app shell. A single national PMTiles/JSON blob will also hit 25 MiB — shard by state/zoom.
5. **Pages builds 500/month, 1 concurrent, 20-min timeout** — daily snapshot = ~30 builds/month, fine; but bot commits on every data change plus preview builds can burn it, and one slow build blocks the account. Note the known Grant Matrix lesson: bot commits ending in `[skip ci]` are honored by Cloudflare Pages and silently stop deploys — snapshot commits must not carry `[skip ci]` if they are meant to deploy.
6. **D1 storage 5 GB / 500 MB per database, KV 1 GB** — not binding for grant/jurisdiction tabular data if geometry stays in static files, not D1 rows.
7. **Cron Triggers: 5/account, 10 ms CPU** — a Worker Cron cannot do the daily import itself. Imports belong in GitHub Actions; Cron, if used at all, only flips a pointer.

**Equal-capability implication:** because static assets are the scalable tier and dynamic quotas are account-global, every community must get the same precomputed snapshot quality — no per-community live queries that would let high-traffic places exhaust the shared 100,000/day pool for everyone else. Fail-open: if the API quota is exhausted, the static site must still answer from the last snapshot with an honest "as of" date.

---

## 2. Census national jurisdiction data

### 2.1 Gazetteer files (2025 preferred; 2024 also published)
Sources: https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2025.html ; https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2024.html ; directory https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer (all accessed 2026-12-25)

- Coverage stated by Census: 119th congressional districts, AIANNH areas, census tracts, **counties, county subdivisions (minor civil divisions / census county divisions), places**, school districts, state legislative districts, **states**, 2020 urban areas, ZCTAs — for the **50 states, District of Columbia, and Puerto Rico**. Island Areas are **not** included (2025 page). Population/housing counts are **not** included. Geography matches the areas for which that year's ACS data are published; entity names/codes are **not** one-to-one with prior ACS/Census vintages.
- Format: all national files are **compressed (zip)**; per-state files are plain **.txt** in the same directory. Secondary description (labeled): each zip holds one pipe-/tab-delimited UTF-8 text file with columns including USPS, GEOID, GEOIDFQ, ANSICODE, NAME, LSAD, FUNCSTAT, ALAND, AWATER, ALAND_SQMI, AWATER_SQMI, INTPTLAT, INTPTLONG (place file) — verify delimiter/columns against the official record-layout page at ingest time, do not hard-code from secondary sources.
- Exact national download URLs (2025; pattern verified in the fetched directory listing; file sizes/dates from that listing, 2025-09-10):
  - States: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_Gaz_state_national.zip (2.8K in listing)
  - Counties: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_Gaz_counties_national.zip (136K)
  - County subdivisions: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_Gaz_cousubs_national.zip (1.4M)
  - Places: https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2025_Gazetteer/2025_Gaz_place_national.zip (1.2M)
  - Also in listing: tracts (2.2M), ZCTA (930K), CBSA (43K), congressional districts (16K), SLDL (163K), SLDU (68K), school districts, urban areas, AIANNH.
  - 2024 equivalents live under https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer with the same naming pattern (e.g. `2024_Gaz_counties_national.zip` 138K, `2024_Gaz_cousubs_national.zip` 1.4M, `2024_Gaz_place_national.zip` 1.2M, `2024_Gaz_state_national.zip` 2.8K, per fetched 2024 listing).
- **Counts:** Census pages fetched do **not** state row counts — official count **UNAVAILABLE** in this pass; count rows at ingest and record the count + SHA-256 in the snapshot manifest. Secondary sources state (do not publish as Census-official): 2025 places **32,350** rows, counties **3,222**, states **52**, county subdivisions **36,427** (secondary compilations of the 2025 Gazetteer, accessed 2026-12-25). These magnitudes matter for §1.6: places + subdivisions alone exceed D1's 100,000 writes/day once indexes and grant rows are added — another reason imports are static snapshots, not D1 reloads.
- Important semantic limit: Gazetteer "places" include **census-designated places (CDPs)**, which are statistical, not incorporated governments; county subdivisions include both functioning minor civil divisions and statistical census county divisions. A grant finder must label FUNCSTAT/LSAD honestly and never present a CDP/CCD as a grant-eligible government without verification. Eligibility is determined by each program's rules, not by presence in the Gazetteer.

### 2.2 GEOID structure
Source: 2024 record layouts https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/gaz-record-layouts/gaz24-record-layouts.html (accessed 2026-12-25), plus secondary join-key descriptions labeled below.

- GEOID is the **fully concatenated geographic code**. Officially stated examples: congressional district = State FIPS + district number; census tract = State FIPS + County FIPS + tract number; **county subdivision = State FIPS + County FIPS + County Subdivision FIPS**.
- Secondary (verify at ingest): place GEOID = STATE + PLACE (**7-digit** state+place); county GEOID = STATE + COUNTY. GEOIDFQ is the fully qualified form (example given: `1600000US0100100` for a place, where 160 is the summary level).
- Design rule: store GEOID as **text** (leading zeros are significant), store vintage year with every row, and never join across vintages on name.

### 2.3 TIGERweb REST
Sources: https://tigerweb.geo.census.gov/tigerwebmain/TIGERweb_restmapservice.html ; http://www.census.gov/data/developers/data-sets/TIGERweb-map-service.html ; https://www.census.gov/data/developers/guidance/api-user-guide.html (accessed 2026-12-25)

- GeoServices REST (ArcGIS-style) services. Directory: `tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb`. Relevant services named in fetched pages: `TIGERweb/State_County`, `TIGERweb/Places_CouSub_ConCity_SubMCD`, plus Legislative, CBSA, School, Tracts_Blocks, Urban, Transportation, Hydro, Labels, AIANNHA, Region_Division.
- Generalized (cartographic) vintages exist (e.g. `Generalized_ACS2025/...`, and 2024/2023/… in the listing); decennial services remain under `Census2020`. The fetched REST page notes the "Current" vintage reflects boundaries in effect for the **2026 ACS** — pin a vintage explicitly; never silently consume "Current" in a reproducible snapshot.
- Census Data API User Guide describes TIGERweb as providing boundaries/shapes referenced by FIPS codes, queryable by FIPS code or lat/lon.
- Rate limits / key requirement for TIGERweb: **UNAVAILABLE** on pages fetched. Do not hammer it per-user from the browser; bulk-download cartographic files (§4) and self-host simplified geometry instead. That is both neighborly and quota-safe.

### 2.4 ACS / Census Data API key requirements — conflicting sources, resolve before building
Sources: Census Data API User Guide PDF https://www.Census.Gov/content/dam/Census/data/developers/api-user-guide/api-user-guide.pdf (dated July 30, 2024 in search result); https://www.census.gov/data/developers/guidance/api-user-guide.html (accessed 2026-12-25)

- Older official guidance: up to **50 variables** in a single query and up to **500 queries per IP address per day** without a key; more than 500/day, or an app making more than 500/day cumulatively, requires registering for a (free) Census key, passed in the request URL.
- A secondary guide (accessed 2026-12-25) claims keys became **mandatory for all data queries in May 2026** and the 500 keyless allowance no longer works, with metadata queries keyless again as of June 2026. This was **not verified on an official Census page in this pass**.
- Safe design either way: obtain a free Census API key, keep it in GitHub Actions secrets / Worker secrets (never in the public repo or client JS), do ACS enrichment **at snapshot build time** (not per visitor), and label ACS values as estimates with vintage + margin of error where shown. Re-verify the current key rule on census.gov/developers before launch and record the verification date.

---

## 3. Federal grant / spending APIs

### 3.1 Grants.gov
Source: https://www.grants.gov/api/api-guide and Search2 page https://www.Grants.Gov/api/common/search2 (accessed 2026-12-25)

- Production base: `https://api.grants.gov`; staging: `https://api.staging.grants.gov`.
- **No authentication required** for `search2` and `fetchOpportunity`. Primary endpoint: `POST https://api.grants.gov/v1/api/search2` with JSON body (e.g. `{"keyword": "health"}`).
- Some other Grants.gov APIs **do** require an API key, obtained by opening a Help Desk ticket; keys must be treated as credentials (never committed/shared).
- Rate limits for search2/fetchOpportunity: **UNAVAILABLE** on official pages fetched. Design as a polite daily snapshot client (paginate, back off, cache, identify with a contact User-Agent where supported), not a per-visitor live proxy — a live proxy would also burn the Workers 100,000/day pool.
- Snapshot honesty: store retrieval timestamp, query parameters, and opportunity IDs; grants open/close — a snapshot is "as of" its timestamp, never presented as live.

### 3.2 SAM.gov
Sources: https://open.gsa.gov/api/opportunities-api (Opportunity Management — federal system accounts); https://open.gsa.gov/api/fh-public-api ; GSA guidance https://buy.gsa.gov/interact/community/47/activity-feed/post/2fc07a43-7d56-4d50-97aa-db80081bd7fc/Helpful_Hints_for_the_New_Contract_Opportunities_Function_in_beta_SAM_gov_How_to_Use_the_Contract_Opportunities_API (accessed 2026-12-25)

- **API key required.** Public API key is requested from the SAM.gov account **Account Details** page (password re-entry required). Federal **system account** keys are a separate, government-only path (government email + System Account Manager/Admin role + approval + registered IPs) — not available to this project and not needed.
- Get Opportunities public endpoint (secondary + GSA docs pattern): `https://api.sam.gov/opportunities/v2/search` with `api_key` query parameter; `postedFrom`/`postedTo` required (MM/dd/yyyy, span ≤ 1 year per secondary docs); `limit` max **1,000** records/page (secondary).
- Rate limits stated in fetched GSA guidance: **Non-Government Users: 10 requests/day; Non-Government Users Associated with an Entity: 1,000 requests/day; Government Users: 1,000 requests/day; Government Users with a System Account: No Limit** (that GSA post). Other fetched GSA/secondary tables give the same 10/day personal non-federal tier and 1,000/day with an entity role. Treat **10/day as the planning number** unless/until an entity-associated role legitimately raises it; each page and each description fetch counts as a request (secondary).
- Implication: SAM.gov is contract opportunities, not the core grant feed. At 10/day it can only be a narrow daily snapshot (few large pages), never a live search backend. Key rotation/expiry terms: secondary sources claim 90-day rotation — **UNAVAILABLE from official page fetched**; verify in SAM.gov Terms of Use before automating, and store the key only in secrets.
- Never share/pool keys across people or communities to evade limits. Equal capability means one lawful snapshot served equally, not key farming.

### 3.3 USASpending
Source: https://api.usaspending.gov/docs/endpoints (accessed 2026-12-25)

- **Endpoints do not currently require any authorization** (official endpoint index). Base pattern `https://api.usaspending.gov/api/v2/...`; search endpoints are POST with JSON filters, e.g. `/api/v2/search/spending_by_award/`, `/api/v2/search/spending_by_award_count/`, `/api/v2/search/spending_by_category/`; agency endpoints under `/api/v2/agency/...`.
- Rate limits: **UNAVAILABLE / not documented** on the official page fetched. Secondary testing reports no published per-key quota (there are no keys) — do not treat that as permission for aggressive concurrency. Use it at snapshot time for historical award context (who got what, where), with paging limits respected (secondary: 100/page, 10,000-record search window — verify against API contracts at build time).
- Freshness lag and award-type semantics must be labeled; USASpending is historical spending, not open opportunities. Never present past awards as available funding.

---

## 4. Free maps

### 4.1 OpenStreetMap + Leaflet
Sources: https://wiki.openstreetmap.org/wiki/Draft_Attribution_Guideline/2021v0.9 ; Leaflet/Protomaps license summaries via https://protomaps.com/about and repository license pages in search results (accessed 2026-12-25)

- OSM data is distributed under the **Open Database License (ODbL)**. Public use requires attribution to **"OpenStreetMap"** (historical forms "© OpenStreetMap contributors" / "© OpenStreetMap" acceptable), making clear the data is available under the ODbL — e.g. linking "OpenStreetMap" to `openstreetmap.org/copyright`. Attribution must be visible without interaction, in the vicinity of the map (typically a corner), legible, and not obscured. Databases must include attribution + ODbL text/link in a likely location (readme/metadata).
- Share-alike: derivative databases carry ODbL obligations; a rendered map is a Produced Work. Keep OSM-derived data separable from Census/public-domain and project data, and document provenance per layer. (This is a summary, not legal advice.)
- Leaflet is **BSD-2-Clause**. The library license does not license the tiles: tile/data terms travel with the data source. The public OSM tile servers run on donated capacity under a tile usage policy (policy details **UNAVAILABLE** in this pass beyond that statement) — a national public site should **self-host** tiles/geometry rather than hotlinking community tile servers at scale.

### 4.2 Protomaps / PMTiles
Sources: https://github.com/protomaps/basemaps ; https://protomaps.com/about (accessed 2026-12-25)

- Protomaps: code **BSD-3**, map design **CC0**, tilesets **ODbL — attribute OSM** ("Web maps … must visibly attribute © OpenStreetMap"). PMTiles specification is **public domain**; reference implementations/CLI **BSD**. Works with Leaflet, MapLibre GL JS, OpenLayers. A PMTiles archive is a single file read via HTTP range requests from static/object storage — no tile server.
- Zero-dollar fit and its catch: self-hosting a regional PMTiles extract fits the static-first model, but Pages caps files at **25 MiB** (§1.2) and R2 is off by standing decision (§1.5). A national basemap will not fit in one Pages file. Options that stay $0: state/regional PMTiles shards ≤25 MiB, lower max zoom, or boundary-only vector layers (Census geometry, §4.3) with no street basemap. Verify range-request behavior on the chosen host before committing; do not assume.
- Attribution to Protomaps itself is requested but not required for unmodified styles (per basemaps repo); OSM attribution **is** required. Forks/products must use a different name.

### 4.3 Census TIGER cartographic boundaries (preferred jurisdiction geometry)
Sources: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.2024.html ; naming convention https://www2.census.gov/geo/tiger/GENZ2024/2024_file_name_def.pdf ; readme https://www2.census.gov/geo/tiger/GENZ2024/description.pdf (accessed 2026-12-25)

- Simplified representations from MAF/TIGER, designed for **small-scale thematic mapping**; clipped to a representative coastline. **Not** for geographic analysis such as area/perimeter calculation, and not a legal/survey boundary — label accordingly in the UI ("simplified boundary for display; not a legal boundary").
- Formats: **shapefile, geodatabase, KML** (since 2019) and **GeoPackage** (as of 2024). Scales: **1:500,000**, **1:5,000,000**, **1:20,000,000** (not all geographies at all scales). 2024 national all-layer bundles listed as: 1:500,000 shapefile **[312 MB]** / geodatabase [186 MB] / geopackage [334 MB]; 1:5,000,000 shapefile [26 MB]; 1:20,000,000 shapefile [2.2 MB] (sizes as listed on the fetched 2024 page; another fetched variant lists different sizes — record exact size/hash at download).
- Naming: `cb_2024_ss_entity_rr.zip` (ss = state FIPS or `us`; rr = `500k`/`5m`/`20m`); FTP root `https://www2.census.gov/geo/tiger/GENZ2024` with `shp/`, `gdb/`, `gpkg/`, `kml/` folders. Attribute formerly AFFGEOID is now **GEOIDFQ**.
- Pipeline: download per-state 1:500,000 place/cousub/county layers in GitHub Actions → simplify/quantize → TopoJSON/GeoJSON or vector tiles sharded by state → static hosting. Census data is U.S. government work; still cite source + vintage on the map and in the data manifest. (Public-domain status stated by secondary sources; Census pages fetched did not state a license — cite provenance regardless.)

### 4.4 Why no Google / Bing / Mapbox satellite
- **Project rule first:** Anthony's standing direction is no Google/Bing/Mapbox satellite (bake open/public imagery such as NAIP where imagery is needed; for the Grant Matrix, boundaries + OSM-derived basemap are sufficient — satellite adds no grant-eligibility information).
- **Zero-dollar / zero lock-in:** commercial map/satellite APIs generally require accounts, keys, and metered terms that conflict with the $0, own-it-outright, every-community-equal mandate and create a single-vendor dependency for a public-interest tool. Specific current pricing/terms for Google Maps Platform, Bing Maps, and Mapbox were **not fetched in this pass (UNAVAILABLE)** — do not quote prices or free quotas for them without a fresh official fetch. The decision does not need those numbers: open data (Census + OSM/Protomaps) fully covers jurisdiction finding, which is the job.

---

## 5. Accessibility, AI governance, and enterprise standards

### 5.1 WCAG 2.2 AA / Section 508 for a public grant finder
Sources: https://www.section508.gov/create/applicability-conformance/ ; WCAG 2.2 summaries checked against W3C Recommendation descriptions in search results (accessed 2026-12-25). Primary W3C text should be consulted at build time: WCAG 2.2 is a W3C Recommendation (October 2023; current version dated December 2024 per secondary sources).

- **Section 508 (Revised Standards) incorporates WCAG 2.0 Level A and AA by reference** and applies it to web and non-web electronic content and software. Section508.gov: a page failing even one of the **38 applicable WCAG success criteria** does not conform. 508 binds federal agencies (and flows to vendors); a community grant finder should still meet it as the enterprise bar — and state/local partners may separately face ADA Title II WCAG 2.1 AA obligations (secondary; verify per partner).
- **Build target: WCAG 2.2 AA.** It is backward-compatible in intent (meeting 2.2 AA covers 2.1/2.0 AA criteria, except removed 4.1.1 Parsing — keep valid HTML anyway for 508 reporting). Four principles: **Perceivable, Operable, Understandable, Robust**. Secondary count: **55** Level A+AA success criteria in WCAG 2.2.
- New-in-2.2 A/AA criteria that directly affect a grant finder: **2.4.11 Focus Not Obscured (Minimum, AA)** — sticky headers/banners must not hide focused controls; **2.5.7 Dragging Movements (AA)** — map pan/drag needs a non-drag alternative (buttons, list view); **2.5.8 Target Size (Minimum, AA)** — targets at least **24×24 CSS pixels** (with exceptions); **3.2.6 Consistent Help (A)**; **3.3.7 Redundant Entry (A)** — don't re-ask jurisdiction/filters already entered; **3.3.8 Accessible Authentication (Minimum, AA)** — no cognitive-test-only login (relevant if accounts are ever added; prefer no-login public access).
- Grant-finder specifics: full keyboard path for search/filters/results (map is never the only way — provide an equivalent list/table); visible focus; text alternatives and data tables for map/chart content; color never the sole carrier of eligibility/status; sufficient contrast; reflow at 375px (Anthony's iPhone 11 is the oldest-device test); labels/instructions and error identification for every form field; status messages announced to assistive tech; plain-language deadlines/amounts with dates in unambiguous format; accessible PDFs/documents or HTML equivalents; language of page declared. Test with keyboard + screen reader, not only automated scanners, and publish an accessibility statement with a contact route — equal capability includes disabled neighbors, full stop.

### 5.2 NIST AI RMF (AI governance)
Source: https://airc.nist.gov/airmf-resources/airmf/5-sec-core/ (AI RMF 1.0, 2023; accessed 2026-12-25)

- Four functions: **Govern, Map, Measure, Manage**. Govern is cross-cutting (culture, policy, accountability, engagement, third-party risk) and informs the other three. Map establishes context and characterizes impacts; Measure applies test/evaluation/verification/validation with metrics; Manage prioritizes, responds, recovers, and communicates. Secondary count: **19 categories / 72 subcategories** total.
- Application to Grant Matrix AI features (if any — e.g. eligibility summarization, matching, drafting): Govern — named human owner, written AI use policy, human decision final (technology informs, never silently governs); Map — intended use, affected communities, failure modes (wrong eligibility advice can cost a town real money); Measure — accuracy checks against source program pages, bias/coverage checks across community sizes, drift monitoring as programs change; Manage — kill switch, correction process, incident log, decommissioning path. AI output must cite the underlying program source, show its "as of" date, and be labeled advisory — never a determination of eligibility. No AI feature ships without a non-AI path to the same information (equal capability).

### 5.3 OSCAL
Sources: https://pages.nist.gov/OSCAL/ ; https://csrc.nist.gov/projects/open-security-controls-assessment-language (accessed 2026-12-25)

- **Open Security Controls Assessment Language**: NIST-led, open-source, machine-readable models (JSON/XML/YAML) for controls, implementations, assessments, and authorization. Fetched pages describe **eight models** supporting control selection → implementation → assessment → authorization (Catalog, Profile, Component Definition, SSP, Assessment Plan, Assessment Results, POA&M, etc.).
- Use here: publish a lightweight OSCAL Component Definition / SSP-style artifact describing the Grant Matrix's controls (accessibility, provenance, secret handling, snapshot integrity) so governments can machine-read the posture. **Honesty limit:** OSCAL artifacts describe controls; they are not an ATO, FedRAMP authorization, or certification, and must never be marketed as such.

### 5.4 OpenAPI 3.1
Sources: OpenAPI summaries in search results referencing spec.openapis.org (accessed 2026-12-25); consult the specification directly at build time.

- OpenAPI is the standard machine-readable description of an HTTP API. Version **3.1** (2021) aligns the Schema Object with **JSON Schema 2020-12** (e.g. `nullable` replaced by `type: [string, "null"]`), adds top-level `webhooks`, optional `paths`, `info.summary`, and SPDX `license.identifier`. (A newer 3.2 exists per secondary sources; 3.1 remains the safe interoperability target — verify tooling support before adopting 3.2.)
- Use here: even a static-JSON "API" should ship an OpenAPI 3.1 document describing endpoints/files, schemas, provenance fields (source, vintage, retrieved-at, hash), error behavior, and rate/quota honesty. Validate the spec and the payloads in CI; version the API and never silently break community integrations.

### 5.5 SBOM — SPDX / CycloneDX
Sources: SBOM format comparisons in search results (accessed 2026-12-25); verify versions at build time.

- **SPDX** (Linux Foundation; license-compliance strength; ISO/IEC 5962 family) and **CycloneDX** (OWASP/Ecma ECMA-424; application-security strength) are the two accepted SBOM formats; regulators generally accept either and mandate neither exclusively (secondary). Current versions per secondary sources: SPDX **3.0.1** (many tools still emit **2.3**), CycloneDX **1.7**. Version claims must be re-verified against spdx.dev / cyclonedx.org when the pipeline is built — tooling lags specifications.
- Use here: generate an SBOM in CI for every release (both formats if tooling allows), publish it with the release, include component name/version/identifier (PURL)/hash/license/relationships, and pair it with Dependabot/OSV scanning. An SBOM is an inventory, not proof of safety.

### 5.6 GitHub public repo — Actions + secret scanning / push protection
Sources: https://docs.github.com/en/billing/concepts/product-billing/github-actions ; https://docs.github.com/en/actions/concepts/billing-and-usage ; https://docs.github.com/en/billing/concepts/product-billing/github-advanced-security (accessed 2026-12-25)

- **Actions on public repositories: standard GitHub-hosted runners are free** and do not draw down included compute; self-hosted runners are free. **Larger runners are billed even on public repos** — stay on standard runners for $0. Private-repo included compute is plan-based (secondary/current docs express it as a dollar allowance; older minute tables: Free **2,000 min/month** — re-verify current expression in billing settings; irrelevant if the repo is public and runners are standard).
- **Secret scanning / push protection:** a subset of Advanced Security features is available to **all public repositories free of charge**; all public repositories have access to **code scanning, secret scanning, and dependency review** (GitHub Docs). Private-repo use requires paid Secret Protection / Code Security licenses. Secondary sources confirm push protection available by default on public repos.
- Enterprise posture for a public Grant Matrix repo: public repo + standard runners = $0 CI for daily snapshots, tests, accessibility checks, SBOM, and deploys; enable secret scanning + push protection + Dependabot + code scanning; branch protection with required reviews/checks; least-privilege `GITHUB_TOKEN` permissions per workflow; pin third-party actions by SHA; keep SAM/Census keys in Actions secrets only; remember the `[skip ci]` lesson (§1.6) and the Actions storage lesson (artifact/cache retention can exhaust included storage — set short retention, don't archive snapshots as Actions artifacts indefinitely).
- Public-repo caution: everything committed is world-readable forever, including snapshot data and history. No personal data, no precise private addresses/coordinates, no unapproved drafts. Scan before flipping visibility and before every release.

---

## 6. Design constraints distilled (for the build plan)

1. **Static-first, snapshot-driven.** GitHub Actions (public repo, standard runners) builds dated, hashed snapshots from Gazetteer + Grants.gov (+ narrow SAM/USASpending context); Pages serves them. Worker/D1 optional thin read layer; site fully functional without it.
2. **Shard everything.** State/county JSON shards and geometry under 20,000 files / 25 MiB per file; no national monolith; no R2 dependency.
3. **Quota budgeting as a feature.** Publish a quota budget (Workers/day, D1 writes/day, KV writes/day, Pages builds/month) with alerts before exhaustion; reserve headroom; fail open to last snapshot with honest staleness labels.
4. **Provenance on every record.** Source, vintage, retrieved-at, GEOID (text), FUNCSTAT/LSAD where applicable, SHA-256 manifest per snapshot. Missing = UNAVAILABLE, never invented. CDPs/CCDs labeled statistical, not governments.
5. **Equal capability.** Same snapshot, same features, no login wall for public grant information, no per-community key pooling, non-AI and non-map paths to every answer, WCAG 2.2 AA target with 508 conformance as floor.
6. **AI governance.** NIST AI RMF Govern/Map/Measure/Manage applied before any AI feature; human decision final; citations + as-of dates; kill switch.
7. **Enterprise artifacts at $0.** OpenAPI 3.1 spec, SPDX + CycloneDX SBOMs, OSCAL component/SSP-style description (honestly labeled, no ATO claim), accessibility statement, security policy, changelog, and reproducible builds — all generated in free public-repo CI.

## 7. UNAVAILABLE / must re-verify before launch

- Cloudflare Pages bandwidth/static-request metering on an official page (secondary claims unlimited — verify on cloudflare.com plans/pricing).
- Grants.gov search2/fetchOpportunity rate limits (official).
- USASpending rate limits / paging caps (official contracts).
- SAM.gov key expiry/rotation terms (official Terms of Use) and whether the 10/day table applies identically to Get Opportunities for this account.
- Census Data API current key mandate (official census.gov/developers) — sources conflict (§2.4).
- TIGERweb rate limits / key requirement (official).
- Official Census Gazetteer row counts (count + hash at ingest instead).
- Current SPDX/CycloneDX/OpenAPI latest versions and tool support at build time.
- Google/Bing/Mapbox pricing/terms — intentionally not fetched; excluded by project rule (§4.4).

*GodFirst. Evidence over theater: every number above traces to a fetched source, and every gap is labeled UNAVAILABLE instead of filled with a guess — so every community, large or small, can trust what the Matrix tells them.*
