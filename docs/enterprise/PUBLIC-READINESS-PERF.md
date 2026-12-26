# Public-Readiness Performance — i-CARE GODFirst Edition

Measured live on 2026-12-25 (America/Chicago) against
<https://tri-state-grant-matrix.pages.dev/> and the read-only Worker at
<https://tri-state-grants-api.atphobia22.workers.dev>. Method: `curl` /
Python `urllib` GETs with `Accept-Encoding: gzip`, following each page's own
initial-load code path (HTML asset references plus the `fetch()` calls its
scripts make on load, before any user interaction). "Wire" is gzip bytes
actually transferred; "decoded" is the uncompressed size the browser parses.
Brotli (what browsers usually negotiate here) is slightly smaller than gzip,
so wire figures are a conservative upper bound. No repository code was
executed for these measurements.

**Headline:** every page is usable on a slow connection, but two pages
defeat their own lazy shard loading by defaulting to "all states", and the
home page eagerly downloads a 307 KB audit snapshot for a below-the-fold
section. None of this costs money on the free tiers — static Pages requests
are unmetered — but it costs time for exactly the small-township, slow-phone
users this platform exists to serve (see
[ACCESSIBILITY.md](ACCESSIBILITY.md): equal capability on a 375px phone).

## Measured initial page weights

| Page | Requests (initial) | Wire (gzip) | Decoded | Heaviest initial payloads |
|---|---:|---:|---:|---|
| `/` | ~14 | 94,610 B (92 KiB) | 651,734 B (637 KiB) | `data/public-records-audit.json` 30,005 B wire / 307,283 B decoded; Worker `/v1/catalog` 10,838 / 80,058; Worker `/v1/audits/latest?limit=250` 10,377 / 66,050; `data/jurisdictions.json` 5,977 / 70,046 |
| `/dashboard` | ~8 | 50,075 B (49 KiB) | 302,091 B (295 KiB) | `data/catalog.json` 11,274 / 94,985; `data/national/manifest.json` 8,116 / 31,864; `data/national/sources/federal.json` 7,463 / 44,366 |
| `/lighthouses` | ~58 | 127,680 B (125 KiB) | 866,566 B (846 KiB) | **all 53 source shards** 101,709 / 685,628; plus `data/catalog.json` 11,274 / 94,985 for the opportunities strip |
| `/us-grant-matrix` | ~56 | 156,657 B (153 KiB) | 927,711 B (906 KiB) | **all 52 state shards** 131,838 / 750,102; `data/us-grant-matrix/federal.json` 15,835 / 140,311 |
| `/apply` | ~2 | 10,446 B (10 KiB) | 31,109 B (31 KiB) | `data/criteria.json` 8,086 / 26,697 — the model citizen |

HTML alone (wire / decoded): `/` 16,149 / 48,122; `/dashboard`
12,713 / 37,228; `/lighthouses` 5,491 / 13,518; `/us-grant-matrix`
3,649 / 9,212; `/apply` 2,360 / 5,112. The home page also loads
`command-center.css` (2,440 / 7,729) and five scripts
(`backend-client.js`, `discovery.js`, `command-center.js`,
`public-records.js`, `jurisdictions.js`; 12,694 B wire / 36,217 B decoded
combined). `/us-grant-matrix` loads `us-grant-matrix.js`
(3,106 / 8,244). The other pages inline their CSS/JS in the HTML, so they
make no separate asset requests.

Reference payload sizes (wire / decoded): `data/catalog.json`
11,274 / 94,985 (101 programs, 9 counties); `data/discovery.json`
3,999 / 22,085; `data/audit.json` 8,904 / 53,166; `data/criteria.json`
8,086 / 26,697; `data/national/states.json` 3,558 / 19,865 (52 records);
`data/national/sources/index.json` ~1,630 / 30,485;
`data/national/sources/manifest.json` 2,601 / 7,305 (53 shards);
`data/national/manifest.json` 8,116 / 31,864 (157 geography shards,
26,969,089 B decoded in total, largest single shard 1,017,391 B — correctly
never loaded whole); `data/us-grant-matrix/index.json` 2,229 / 19,842
(52 states, 944 records total); `data/agents/index.json` 1,303 / 21,213.

## Lazy shard loading: present, but bypassed by defaults

The sharding itself is good and verified live:

- National geography is split into 157 shards (counties / places /
  subdivisions per state) behind `data/national/manifest.json`; no page
  downloads the 27 MB total. The dashboard fetches only the manifest
  initially and a state's source shard only when that state is chosen.
- Lighthouse sources are 53 shards (52 states/DC/PR + federal) behind
  `data/national/sources/manifest.json`, with an in-page `shardCache`.
- US Grant Matrix records are 52 state shards plus `federal.json`, with a
  `stateCache` map; choosing one state downloads one shard
  (~2.5 KB wire average) plus the already-loaded federal file.
- Dashboard semantic search loads `data/search/<code>.json` only on search;
  the Worker `/v1/usa/<state>/overview` call happens only on state select.

**But the two matrix pages default to "all", so first paint downloads every
shard anyway:**

1. `/lighthouses` defaults its state select to "All states + federal", so
   `render()` calls `allEntries()`, which fetches all 53 shards
   **sequentially** (`for … await loadShard(...)`) — 101,709 B wire and 53
   round trips in series before results render. On a 300 ms-RTT rural
   connection that serial chain alone can take several seconds.
2. `/us-grant-matrix` defaults its scope to "ALL — federal + every state",
   so `render()` fetches all 52 state shards (in parallel, at least) —
   131,838 B wire — to show the first 24 cards.

Recommended fixes, in order of safety (product decisions for the owner,
not silently staged):

- **Parallelize `allEntries()`** on `/lighthouses` with `Promise.all`
  (order-preserving). Zero behavior change; removes the serial round trips.
- **Default both pages to federal-only** (or to the visitor's hash state
  when present, which both already support) and load state shards on
  demand, keeping "All" as an explicit choice. This cuts initial wire
  weight by ~80% on both pages. It changes what a first-time visitor sees,
  so it needs the owner's word.
- Alternatively keep the "all" default but render from the index/manifest
  summaries first and stream shards in — more code, same bytes.

## Other heavy initial loads

- **Home page public-records audit (30,005 B wire / 307,283 B decoded)** is
  fetched eagerly by `public-records.js` for a section far below the fold,
  and the service worker precaches it too (15 precache assets, ~109 KB wire
  total, including both `/` and `/index.html` and the full catalog/audit).
  **Staged fix in this change set:** `site/public-records.js` now loads the
  registry + audit lazily when the section approaches the viewport
  (`IntersectionObserver`, with an immediate-load fallback where that API is
  unavailable, and the existing Reload button still forces a load), and
  `site/service-worker.js` drops the two public-records JSON files from the
  install precache (cache version bumped) while still runtime-caching them
  after first view. Trade-off, stated plainly: the public-records section
  is no longer available offline on a first visit that never scrolled to
  it; everything else about the offline shell is unchanged.
- **Home page Worker calls:** one visit makes three Worker requests
  (`/v1/catalog`, `/v1/discover?limit=200`, `/v1/audits/latest?limit=250`)
  when the API is configured, each `cache: "no-store"`. That is the main
  free-tier consumption on the site (see guardrails below). The static
  fallbacks (`catalog.json`, `discovery.json`, `audit.json`) are only
  fetched if the Worker fails — good — but there is no client-side caching
  between visits, so repeat visits re-spend the same three requests.
- **Dashboard** loads six JSON files in parallel plus
  `data/agents/index.json` on `DOMContentLoaded` (49 KiB wire total —
  acceptable). `data/national/manifest.json` (8,116 B wire) is only used
  for coverage counts; if it grows, split the totals into the index.
- **Cache headers:** every Pages response currently sends
  `Cache-Control: public, max-age=0, must-revalidate`, and several fetches
  add `cache: "no-store"`. Freshness is the right default for grant data,
  but hashed/immutable assets and the dated shard files could safely take
  a short `max-age` with `stale-while-revalidate` via `site/_headers`.
  Not staged here: header policy belongs with the security change set so
  the two do not collide, and any data-file caching must preserve the
  "agency notice controls / check the date" honesty labels.
- **Compression is working:** HTML/CSS/JS/JSON all serve gzip (and brotli
  to browsers). JSON compresses ~8–18×; decoded size, not wire size, is
  the phone CPU/memory cost — another reason to shard-and-lazy-load rather
  than ship one big file.

## Free-tier guardrails (zero-dollar operation)

Limits below are the Cloudflare Workers Free plan figures as published in
Cloudflare's documentation when checked for this document; re-verify at
the links before relying on them, because Cloudflare can change them.
Static asset requests on Pages do not count against the Workers request
allowance; Worker invocations (the API) do.

| Resource | Free-plan limit | What it means here | Guardrail |
|---|---|---|---|
| Workers requests | 100,000 / day (resets 00:00 UTC) | Home page ≈ 3 Worker requests/visit → ~33,000 home visits/day before the API stops answering and every visitor falls back to static snapshots. Dashboard/US-matrix state views add ~1 request each. | Keep per-visit Worker calls ≤ 3; prefer static shards for anything that does not need D1; the static fallback must always work (it does today). Watch the Cloudflare dashboard request graph after any publicity. |
| Workers CPU time | 10 ms per HTTP request | JSON serialization of big result sets is the risk (`/v1/catalog` is 80,058 B decoded; `/v1/audits/latest?limit=250` 66,050 B). | Keep `limit` parameters bounded and honored; avoid unbounded list endpoints; precompute in D1/static files instead of computing per request. |
| Workers subrequests | 50 per invocation | Any route fanning out to per-state fetches must stay well under this. | Batch D1 queries; never loop-fetch 52 shards inside one Worker request. |
| Pages files | 20,000 files per deployment | Current shard counts (157 geography + 53 sources + 52 matrix + site files) are nowhere near this, but per-place/per-township files would be (32,333 places). | Shard by state/kind, never by individual place; check file count in the deploy workflow before adding a new shard family. |
| Pages file size | 25 MiB per file | Largest current shard is ~1.0 MB decoded. | Keep every generated JSON shard ≤ ~2 MB decoded; split by kind/state if one grows past that. |
| D1 rows read | 5,000,000 / day | A catalog read scanning ~101 programs is trivial; unindexed scans over audit history are not. | Index lookup columns; keep audit retention bounded; check `rows_read` in query metadata when adding routes. |
| D1 rows written | 100,000 / day | Daily audit/discovery imports are bounded and deduplicated. | Keep imports idempotent and batched; never write per page-view. |
| D1 storage | 5 GB total, 500 MB per database, 10 databases | Catalog + bounded audit records are far below this. | Prune audit history on a schedule; do not store documents/PDFs in D1. |
| D1 queries per invocation | 50 (Free) | Same fan-out caution as subrequests. | One batched query over N looped queries. |

Failure mode at every limit above is "API unavailable → static snapshot",
never a bill: there is no payment method on the account by design (see
[ZERO-DOLLAR.md](ZERO-DOLLAR.md)). The readiness endpoint reports
`warnings: []` today; treat a non-empty `warnings` array as the first
signal to investigate.

## Status and health links

- Worker readiness (counts + warnings): <https://tri-state-grants-api.atphobia22.workers.dev/readyz>
- Worker liveness: <https://tri-state-grants-api.atphobia22.workers.dev/healthz>
- Worker version / provenance: <https://tri-state-grants-api.atphobia22.workers.dev/version>
- USA sample route: <https://tri-state-grants-api.atphobia22.workers.dev/v1/usa/IN/overview>
- Live site: <https://tri-state-grant-matrix.pages.dev/> ·
  [dashboard](https://tri-state-grant-matrix.pages.dev/dashboard) ·
  [lighthouses](https://tri-state-grant-matrix.pages.dev/lighthouses) ·
  [US Grant Matrix](https://tri-state-grant-matrix.pages.dev/us-grant-matrix) ·
  [apply](https://tri-state-grant-matrix.pages.dev/apply)
- Deployment history: <https://github.com/ATphobia22/Tri-State-Grant-Matrix/actions>
- Cloudflare limits reference: <https://developers.cloudflare.com/workers/platform/limits/> ·
  D1 pricing/limits: <https://developers.cloudflare.com/d1/platform/pricing>

## Repeatable check

```bash
python3 scripts/public_readiness_smoke.py          # core checks; expected-after-push reported separately
python3 scripts/public_readiness_smoke.py --strict # after robots/sitemap/404/headers are deployed
```

The smoke script prints each page's wire/decoded weight, so a regression in
initial page weight shows up in the same run that verifies the pages,
indexes, headers, and Worker routes. Performance budgets to hold:
HTML ≤ 20 KB wire per page; initial load ≤ 100 KB wire per page (the two
"all states" defaults are the known exceptions until the owner decides on
the default-scope change); no single JSON shard > 2 MB decoded; ≤ 3 Worker
requests per page visit.

A connected API or a fast page is not verification: eligibility, deadlines,
and award rules are whatever the current official agency notice says.
