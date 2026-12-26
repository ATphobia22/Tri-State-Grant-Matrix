# National APIs — Worker v2.4.0

Read-only, anonymous aggregation over already-published snapshots on the
Cloudflare Pages site (`{PUBLIC_SITE_URL}data/…`). No D1, no credential,
no live upstream beyond the Pages snapshots. Snapshot responses are
cached per-isolate for 5 minutes; a missing snapshot is reported
`UNAVAILABLE` (fail-open), never invented and never a hard 500.
Implementation: `cloudflare/src/national.mjs`, routed from
`cloudflare/src/handler.mjs` after the v2.3 per-state USA routes (so
`/v1/usa/{state}/sources` keeps its v2.3 meaning). Every route below
also answers under its `/v1/…` alias with an identical payload.

## Honesty contract

- `eligibility_verified: false` and `listed_is_verified: false` in
  every payload. Listed / connected / human_verified describe source
  identity/category evidence only — never proof of facilities,
  coverage, program eligibility, deadlines, or amounts. Verify in the
  official NOFO/source.
- Missing data is `UNAVAILABLE` (null value + explicit status), never
  zero or invented. Filters are search filters, never eligibility
  determinations (`filter_is_eligibility_decision: false`,
  `county_match_is_eligibility_decision: false`).
- Every response carries `sources` provenance per snapshot: URL,
  `OBSERVED`/`UNAVAILABLE`, `as_of`, and whether it was cache-served.
- Lighthouse scores are editorial assessments of a business's type and
  public offer — never a government rating, customer rating, clinical
  or legal finding, and never a judgment of an owner's character.
  Historical scores are preserved exactly as supplied and are never
  recalculated; unscored candidates carry null scores.

## Routes

### `GET /api/lighthouse/assessments`

Historical November 2026 Lighthouse Test scorecards (12 businesses)
plus discovered-but-unscored candidates (7 location records; Penny Lane
Coffeehouse has two pins, one business). Exactly five dimensions on a
0–100 scale — Financial, Psychological / Emotional, Physical,
Vocational, Spiritual — with a separate `lighthouse_score` and
`net_score`/`net_verdict` (Positive/Negative), per
`docs/ICARE-LIGHTHOUSE-AND-CRISIS-WATCH.md` in
ATphobia22/I-CARE-GODFirst. `historical: true, incomplete: true`:
source URLs for the 12 scorecards are `UNAVAILABLE` in the snapshot and
current operation is not independently verified.
Params: `state`, `verdict=positive|negative`, `scored=true|false`, `q`,
`limit` (≤200), `offset`. With `state`, a separate
`state_coverage_context` (coverage-scores row) is included, explicitly
`is_lighthouse_assessment: false` — source-category coverage is never
merged into dimension scores.
Snapshot: `data/lighthouse/assessments.json`
(schema `icare.lighthouse.assessments.v1`, generated from the source
repo's `data/seed/businesses.json` + ledger `entity_discoveries`).

### `GET /api/usa/research/ledger`

Canonical research ledger (`data/registry/source-ledger.json`, copied
verbatim from ATphobia22/I-CARE-GODFirst): canonical source IDs with
URL-deduplication policy (156 records), research queue, append-only
audit events (63), entity discoveries / candidates (19), 50-state
coverage, and dated funding leads (46). The response joins the live
52-state package index as `state_package_matrix` (adds DC/PR and
current package verification; layers labeled, never silently merged).
Params: `section=sources|candidates|funding_leads|audit_events|research_queue|state_coverage`
(default: all sections, each paginated), `state` (filters
state_coverage; sources keep that state + US), `limit` (≤500),
`offset`. If the ledger snapshot is unpublished, the route fails open:
200 with `status: UNAVAILABLE`, the derived package matrix, and null
ledger sections.

### `GET /api/usa/states`

All 52 packages (50 states + DC + PR) from
`data/state-packages/index.json` joined with `data/coverage-scores.json`
(score, band, unavailable categories; `UNAVAILABLE` when unscored).
Live snapshot at build time: 2,112 package sources, 1,661
human-verified. Params: `q`, `limit` (≤100), `offset`.

### `GET /api/usa/counties?state_fips=18`

County equivalents from `data/state-packages/{STATE}/counties.json`
(Census 2024 Gazetteer, OBSERVED). `state_fips` (2-digit) or `state`
(code/FIPS) is required. Geography/routing only. Params: `q`,
`limit` (≤1000), `offset`.

### `GET /api/usa/funding/search?q=&state=&category=`

United States Grant Matrix records: the federal shard
(`data/us-grant-matrix/federal.json` — federal opportunities, federal
pathways, curated federal programs) plus, when `state` names a state,
that state's shard (`data/us-grant-matrix/states/{FIPS}.json` — state
pathways, curated state programs). `state=US|FED` or omitted is
federal only. Sorted by `close_date`. Pathway records carry no
deadline or amount unless an official source published one.
Params: `q`, `state`, `category`, `layer`, `status`, `limit` (≤200),
`offset`.

### `GET /api/usa/sources?state=&category=&verification=`

With `state`: that state package's full source records
(`data/state-packages/{STATE}/sources.json`), filtered by `category`,
`verification` (`human_verified|connected|listed|unavailable`), `q`.
Without `state`: the national registry coverage matrix
(`data/national/sources/index.json`) expanded to state×category cells
(728 cells); cell URLs are `UNAVAILABLE` by design with a
`detail_route` into the state package — the 2,112 package source
records live in per-state files and are not fanned out per request.
Params: `limit` (≤500), `offset`.

### `GET /api/usa/state/{state}/package`

Full state package: `state.json` + `counties.json` + `sources.json`
from `data/state-packages/{STATE}/`, plus its coverage-scores row.
`{state}` accepts a 2-letter code (incl. DC/PR) or 2-digit FIPS.
`?include=state,counties,sources,coverage` trims sections (default
all). Any unpublished section is `UNAVAILABLE`; 503 only when no
section is available at all.

## Errors

`400` invalid parameter, `404` unknown state, `503` with
`status: UNAVAILABLE` when a required snapshot is unpublished. Error
bodies keep `eligibility_verified: false`. Non-GET/HEAD remains `405`
(the only non-GET route is still the admin-gated `POST /v1/sync/…`).

## Versioning

Worker `SOURCE_VERSION`, `CONNECTORS_VERSION`, `NATIONAL_VERSION`,
`cloudflare/package.json`, and this OpenAPI document all read `2.4.0`.
Tests: `cloudflare/tests/national-api.test.mjs` (mock snapshot
fetcher; no network, no D1).
