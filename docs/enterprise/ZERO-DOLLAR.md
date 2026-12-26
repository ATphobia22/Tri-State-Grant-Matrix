# Zero-Dollar Architecture — Tri-State Grant Matrix

> Directive (Anthony, 2026-12-25): enterprise-grade and deployment-ready at
> zero dollars, so every community — including the smallest township with no
> IT budget — can run or use this. No payment method is required to operate.
> R2 and Zero Trust Access stay OFF (owner decision 2026-12-23: no card
> checkout); use the no-card alternatives below.

## Principle

Static-first, open-source, self-hostable. Every feature maps to a free
implementation, a known ceiling, and an escape hatch that does not require
paying or rewriting. If a feature cannot be done at $0, it is redesigned or
deferred — never quietly put behind a card.

## Feature → free implementation → ceiling → escape hatch

| Feature | Free implementation | Ceiling (verify at source) | Escape hatch / self-host |
|---|---|---|---|
| Static site | Cloudflare Pages | 500 builds/mo, 1 concurrent, 20,000 files/site, 25 MiB/file | Any static host; `site/` is plain files |
| API | Cloudflare Workers (Free) | 100,000 requests/day, 10 ms CPU/invocation, 50 subrequests | Same Worker code on a home server / any JS runtime; or static packs |
| Database | Cloudflare D1 (SQLite) | 5M rows read/day, 100k rows written/day, 5 GB total, 10 DBs, 500 MB/DB | SQLite file anywhere — D1 is SQLite; export and self-host |
| Catalog source of truth | Git repo (versioned JSON) | Repo size practical limits | Clone = full copy; no lock-in |
| Scheduled monitor | GitHub Actions / cron | Verify-at-source (below) | Any cron on any machine running `scripts/` |
| Maps | OSM + Leaflet + PMTiles (static) | Tile hosting = static files | Self-host PMTiles; see [MAPS.md](MAPS.md) |
| Jurisdiction registry | Census TIGER/gazetteer (public domain) | Download size | Static sharded JSON in repo |
| Search/filter | Client-side over static shards + Worker queries | Shard size per state | Precomputed static indexes |
| Audits/freshness | Monitor snapshot + `/v1/audits/latest` | D1 row quotas | Static audit JSON in repo |
| Docs | Markdown in repo | — | Renders anywhere |
| CI checks | GitHub Actions (public repo) | Verify-at-source | Local test run (`tests/`) |

## Verified limits (fetched 2026-12-25)

These numbers were fetched from Cloudflare's own D1 pricing page via search
on 2026-12-25. Limits change; re-verify at source before relying on them.

- **D1 (Workers Free):** 5 million rows read/day, 100,000 rows written/day,
  5 GB total storage, 10 databases. Daily limits reset 00:00 UTC; hitting a
  daily limit blocks queries until reset.
  Source: https://developers.cloudflare.com/d1/platform/pricing
- **Workers / Pages ceilings** (100,000 requests/day, 10 ms CPU; Pages
  500 builds/mo, 20,000 files, 25 MiB/file) are widely documented in
  Cloudflare's limits pages and were corroborated by multiple secondary
  sources on 2026-12-25, but treat the official pages as authoritative:
  - Workers limits: https://developers.cloudflare.com/workers/platform/limits/
  - Workers pricing: https://developers.cloudflare.com/workers/platform/pricing/
  - Pages limits: https://developers.cloudflare.com/pages/platform/limits/
  - D1 limits: https://developers.cloudflare.com/d1/platform/limits/

### Verify-at-source (not fetched; do not quote numbers until checked)

- GitHub Actions minutes/storage for public vs private repos:
  https://docs.github.com/en/billing/concepts/product-billing/github-actions
- Census TIGER/Line and gazetteer file sizes and update cadence:
  https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html
- OpenStreetMap tile usage policy (bulk/hosted tiles):
  https://operations.osmfoundation.org/policies/tiles/
- Grants.gov API rate limits (if/when integrated):
  https://www.grants.gov/api/api-guide

## Design rules that keep it at $0

1. **Static asset requests are free and unlimited** on Pages/Workers — so
   push work to build time and the client. The catalog, registry shards,
   map tiles (PMTiles), and docs are static.
2. **Worker CPU is the scarcest resource** (10 ms/invocation on Free).
   Handlers do indexed D1 lookups and return JSON; no heavy computation,
   no per-request aggregation over the whole catalog.
3. **D1 reads count rows scanned.** Index every filtered column
   (`county`, `jurisdiction_type`, `state`); paginate; never `SELECT *`
   over growing tables.
4. **Writes are batched and rare.** The daily monitor writes snapshots;
   users never write. 100k rows written/day is ample for curation.
5. **No egress traps.** Catalog exports are static files in the repo —
   anyone can mirror the whole system with `git clone`.
6. **No card-required services.** If a Cloudflare feature needs a payment
   method (e.g., R2, Zero Trust Access as configured 2026-12-23), it is
   out; find the no-card equivalent (static files, D1, repo storage).

## When free ceilings approach

In order, before ever paying:

1. Cache harder (static shards, longer cache headers, client-side filter).
2. Shard by state (ADR-0002) so each shard's queries scan fewer rows.
3. Move read traffic to static packs; keep Worker for search/audit only.
4. Self-host: the same open code on a home server or community machine
   (SQLite + static files + a small JS runtime). A township can run its
   own copy on hardware it already owns.
5. Only if the owner explicitly chooses: a paid tier. That is an owner
   decision, never a silent upgrade, and the system must remain fully
   operable at $0 for everyone else.

## Cost honesty

"$0" means no platform bill to operate. It does not mean no effort:
curation is human work, and the human review gate
([AI-GOVERNANCE.md](AI-GOVERNANCE.md)) is where quality comes from.
Do not claim uptime SLAs free tiers do not offer; the runbook
([RUNBOOK.md](RUNBOOK.md)) covers degradation honestly.
