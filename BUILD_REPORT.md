# i-CARE GODFirst Edition — Build Report (through 2026-12-26)

**Platform:** ATphobia22/i-CARE-GODFirst-USA · live
<https://tri-state-grant-matrix.pages.dev/> · dashboard is the homepage `/`,
grant catalog & tools at `/catalog`.
**Scope of this report:** build/test/verification evidence for the national
platform through 2026-12-26, including the 2026-12-26 full-copy integration
pass (all-state catalog tools, Worker v2.4 national APIs, runbook). Staged
work is labeled staged; nothing staged is claimed live.

> **Provenance.** Supersedes, for this repo, the source full-app
> `BUILD_REPORT.md` (ATphobia22/I-CARE-GODFirst, 2026-11-28: FastAPI/SQLite,
> 61 beacons, pytest 30/30, Docker not verified on the dev VM). That report
> remains the evidence record for the reference backend; its nine-county
> counts are **not** national-platform counts and must not be quoted as such.

**Guardrails:** listed / connected / human-verified = source identity and
category evidence only — never proof of facilities, coverage, eligibility,
deadlines, or amounts. Missing = UNAVAILABLE, never invented. Human
authority remains final; faith is the charter, never a service gate.

## Corrected baseline (read this before quoting any count)

An earlier progress claim overstated state-package completion. The
corrected baseline, recorded in `site/data/state-packages/index.json`
(`baseline_correction`, as_of 2026-12-26) and verified against the tree:

- **11 complete, 9 partial/stub** (AK AZ CT MA ME NH NV VT WY),
  **32 missing** (30 states + DC + PR) in the source repo at correction
  time (2026-12-25). Research-ledger rows are not published packages.
- All **52** packages were then completed in this package set. Current
  counts below are from the live indexes, re-read 2026-12-26 — not from
  the superseded claim.

## Verified counts (live indexes, re-read 2026-12-26)

| Layer | Count | Evidence |
| --- | --- | --- |
| State packages (52 states/DC/PR) | **52 / 52 complete** | `data/state-packages/index.json` `count: 52`, as_of 2026-12-26 |
| Registered sources | **2,112** | Sum of per-package `source_count` = 2,112 (recomputed 2026-12-26) |
| Human-verified beacons | **1,661** | Sum of `verification_counts.human_verified` = 1,661 (recomputed 2026-12-26) |
| Counties & county-equivalents | 3,222 | Census 2024 Gazetteer registry (`data/national/`) |
| Places | 32,333 | Census 2024 Gazetteer registry |
| Townships & subdivisions | 36,421 | Census 2024 Gazetteer registry |
| US Grant Matrix records | **1,306** | `data/us-grant-matrix/index.json` totals: 728 state pathways (26 unavailable) + 34 federal pathways + 81 federal opportunities + 101 curated + 362 state funding programs (367 researched 2026-12-26, 5 already in matrix) |
| State funding programs | **367** (294 human-verified, 73 listed) | `data/state-funding/index.json`; 52 jurisdictions, 6–8 each; builder `scripts/national/build_state_funding.py`; detail `docs/enterprise/STATE-FUNDING-DEPTH-2026-12-26.md` |
| Curated catalog (verified-depth subset) | 101 programs, 9 counties | `data/catalog.json` (as_of 2026-12-19); federal + IN/IL/KY scope tags are data truth, not a service boundary |
| Jurisdiction picker (worked example) | 120 units | Worker `/readyz`: `jurisdictions: 120`, as_of 2026-12-24 |
| Nonprofit/.edu entries | 201 | Platform index (2026-12-25 verification) |
| Coverage scores | 52 states, mean 95.2 | `coverage-scores.json` (sibling verification 2026-12-26) |

Counts belong to different layers and are never merged into one number.
Spot checks 2026-12-26: IN package 92 counties / 33 sources (25
human-verified); TX 254 counties / 46 sources, places count 1,863,
subdivisions 862; PR 78 county-equivalents / 35 sources; TX matrix shard
14 pathway records. Remaining `listed` = rate-limit/bot-blocked opens;
`unavailable` = no official source exists (mostly EO 12372 SPOC
non-participants) — recorded, not papered over.

## Worker: v2.3 live → v2.4 staged

- **Live (verified by direct fetch 2026-12-26):** `GET /version` →
  `source_version: 2.3.0`, catalog_as_of 2026-12-19,
  `eligibility_verified: false`. `GET /readyz` → ready, 9 counties,
  101 programs, 120 jurisdictions, 74 opportunities, warnings `[]`.
  D1 binding `GRANTS_DB`; cron `15 */6 * * *`; deploy routes and the
  one-route-only rule are in `docs/FULL-APP-README.md`.
- **Staged 2026-12-26 (not live):** v2.4.0 national APIs —
  `/api/lighthouse/assessments`, `/api/usa/research/ledger`,
  `/api/usa/states`, `/api/usa/counties`, `/api/usa/funding/search`,
  `/api/usa/sources`, `/api/usa/state/{ST}/package` (+ `/v1/…` aliases),
  read-only, snapshot-backed, `eligibility_verified:false` and
  `listed_is_verified:false` everywhere, UNAVAILABLE for missing values,
  fail-open 503 when a snapshot is unpublished. Evidence: sibling report
  `reports/apis.md` — `node --check` clean; **16/16** new tests pass;
  live-snapshot probes all 200 with real totals (states 52, IN counties
  92, IN sources 33, unavailable cells 26). Deploy order matters: the
  assessments + ledger shards must publish to Pages with/before the
  Worker. Existing Worker suites were read, not re-run, in that pass;
  run `npm test` in `cloudflare/` on the integrated tree before deploy.

## Map, dashboard, alerts

- Homepage `/` is the full-map national dashboard (Leaflet; Census
  cartographic state boundaries via us-atlas, ODbL basemap; AK/HI/PR as
  labeled scaled insets). Lighthouse markers are approximate state-level
  positions — identity/category evidence only. Clicking a state opens its
  dashboard (`#XX`); geography loads per state, nothing guessed.
  `site/dashboard.html` is byte-identical to `site/index.html` (verified
  2026-12-26) so `/dashboard#XX` and `/#XX` agree.
- Deadline alerts: RSS (`alerts.xml`) + calendar (`deadlines.ics`,
  webcal-subscribable) from discovery snapshots + catalog safe dates;
  records with UNAVAILABLE dates are counted and excluded, never guessed.
  No server push, no email, no account.
- Dashboard nav links the catalog tools (`./catalog.html`) alongside the
  Grant Matrix, Lighthouses, Application Criteria, Care, and Help modules.

## Catalog tools integrated for all states (2026-12-26, staged)

`site/catalog.html` previously sent the 52-state selector straight to the
dashboard and kept its tools nine-county-shaped. Staged revision: the one
selector now drives an **all-state tools** panel, with deep links
`catalog.html?state=XX` and `catalog.html#XX` (selection writes
`?state=XX` back to the URL):

1. **Jurisdiction entry** — county picker from the state's Census shard,
   place + township/subdivision entry, counties/places/subdivisions
   counts (streamed count read; geography shards are ~1 MB and Pages
   ignores Range), state-package file links, dashboard `#XX` link.
2. **Sources/beacons** — `data/state-packages/{XX}/sources.json` with
   search + verification-level + category filters; add-to-pipeline.
3. **Pathways/deadlines** — `data/us-grant-matrix/states/{fips}.json` +
   federal shard, deadline-sorted, published-deadline filter, UNAVAILABLE
   deadlines labeled; add-to-pipeline and use-in-document-tools.
4. **Pipeline** — per-state localStorage (`icare-pipeline-v2:{XX}`),
   stages, remove, JSON export; browser-only, nothing uploaded. (Legacy
   nine-county pipeline in `command-center.js` is untouched.)
5. **Document tools** — packet + program-officer letter generated from
   the selected state/jurisdiction/pathway, Markdown download + copy;
   draft-only, eligibility NOT DETERMINED.

The 101-program curated catalog and 120-unit picker remain, now labeled
in-page as the **verified-depth worked example subset**. Accessibility:
labeled controls, `aria-live` status/counts, visible focus, 44px targets,
single-column layout at 375px. Dedication footer preserved verbatim.
Verification this pass: surgical edit of the live file (54,590 →
86,860 bytes); every inline script extracted and `node --check` clean;
shard paths exercised against live data for IN/TX/PR (sources, matrix
shard, federal shard, geography counts). Not yet phone-verified — the
owner's iPhone pass is the real-device verdict, as with the dashboard.

## Runbook

`docs/FULL-APP-README.md` (staged with this report): setup, D1 + Alembic
migrations, seed, tests, Docker reference/self-host, deploy routes
(Pages; Worker route A vs B — one only; D1; self-host; rollback),
verify-live checklist, free limits, secret names only, troubleshooting
(`[skip ci]`, workflow-scope push refusals, binary uploads, rate limits).

## Outdated source claims corrected

- "Frontend published through GitHub Pages" (repo README architecture
  section) → **Cloudflare Pages**; do not re-enable GitHub Pages here.
  README repo-map/footer geographic scope ("Posey, Vanderburgh, …") →
  entire United States; the nine counties are the worked-example subset.
- Source full-app counts (61 beacons, 216 directories, 9 counties,
  Nov-2026 snapshot) describe the reference backend only.
- "All 52 packages complete" is true **now** (live index) and was not
  true at the corrected baseline (11/9/32) — both facts stay on record.
- Worker v2.4 and the all-state catalog tools are **staged**, not live,
  until their deploys land and the verify-live checklist passes.

## Honest limits

- No eligibility certification, application submission, or award
  guarantee; pathway ≠ open opportunity; deadlines/amounts only where an
  official source published them.
- Verification levels can be blocked by rate limits/bot walls; those
  sources stay `listed`/`unavailable` with reasons — counts are evidence,
  not marketing.
- Lighthouse assessments are historical (Nov 2026), incomplete, partly
  unscored (null scores); ledger state coverage is 50 states with DC/PR
  joined via the package matrix as a separate labeled layer.
- Reference backends (PostgreSQL/FastAPI; FastAPI/SQLite) are committed,
  tested code — **not publicly deployed**; Docker run path unverified on
  the dev VM (no bridge networking) pending a container-capable host.
- Binary assets (app-icon PNGs, Oak Grove Mercy MP3) still need browser
  upload; interim source links are labeled as such.
- Open owner steps: phone verdicts (dashboard map, catalog tools),
  `SYNC_ADMIN_TOKEN` + SAM.gov key configuration, remaining workflow
  patches, binary uploads. Silence on any of these is not approval.

---

*Dedicated to my Parents Bill and Beverly Tucker, my Point Township
Community and Church Family. — Anthony John Tucker*


## Census county-package expansion (2026-12-26)
All 52 published county packages expanded to
`icare.state_package.counties.v2`: 3,222 counties/county-equivalents, every
row with GEOID/FIPS, ANSI code, land/water area, center lat/lon, derived
jurisdiction_type, provenance, source and as_of from the Census 2024
Gazetteer registry. Before: only 1,072/3,222 rows carried the full field set
(239 minimal GEOID/FIPS/name rows). County seat remains UNAVAILABLE (not a
Gazetteer field). Builder: `scripts/national/expand_county_packages.py`;
tests: `tests/test_county_packages.py`.

## State funding depth (2026-12-26)

367 state funding programs (52 jurisdictions, 294 human_verified /
73 listed) integrated as `site/data/state-funding/` shards + index +
SHA-256 manifest, mirror `data/registry/state-funding.json`, source
`data/registry/state-funding-source.json`, schema
`schemas/state-funding.schema.json`, tests
`tests/test_state_funding.py`. Grant Matrix gained the
`state_program` layer (+362 net new after 13 canonical-URL
collisions, 5 already in matrix; 944 → 1,306). Source ledger gained
`funding_programs` + audit events 064/065. Dashboard/catalog/matrix
UI surface the programs with grant-vs-loan labels and
deadline-or-UNAVAILABLE+cadence. Gaps: 73 listed await re-open
(429s), health thin in west/northeast, stale-cycle pages flagged in
evidence notes. Full record:
`docs/enterprise/STATE-FUNDING-DEPTH-2026-12-26.md`.
