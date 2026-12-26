# Project State — i-CARE GODFirst Edition (restart document)

Updated 2026-12-26. Canonical repo ATphobia22/i-CARE-GODFirst-USA, site
https://tri-state-grant-matrix.pages.dev/ (dashboard is homepage), Worker
tri-state-grants-api (v2.3.0 live; v2.4.0 national APIs staged in this change).

Truth baseline: 52/52 state packages complete (corrected source baseline was
11 complete / 9 partial-stub / 32 missing; ledger rows never equaled packages),
2,112 sources, 1,661 human-verified (identity/category only), 1,306 matrix records.
Every state, community, and family is home; faith is charter, never a service gate.
Listed/connected is never verified facilities, coverage, or eligibility; missing
is UNAVAILABLE, never invented.

Restart: read docs/FULL-APP-README.md (setup/migrations/seed/tests/Docker/
verify-live), BUILD_REPORT.md (evidence), docs/enterprise/NATIONAL-APIS.md.
Durable research ledger: data/registry/source-ledger.json (canonical source IDs,
state coverage, duplicate-prevention, candidates, append-only audit events);
served copy site/data/registry/source-ledger.json; API GET /api/usa/research/ledger.
Auto-refresh: .github/workflows/usa-source-refresh.yml (6-hourly; never [skip ci]).
Workflow files land via GitHub web editor, not the Muse GitHub App.

## Census county expansion (2026-12-26)
All 52 county packages expanded to `icare.state_package.counties.v2`
(3,222 counties/county-equivalents, full Census 2024 Gazetteer fields;
county seat UNAVAILABLE). Current platform counts: 2,112 sources,
1,661 human-verified. Builder `scripts/national/expand_county_packages.py`.

## State funding depth (2026-12-26)
367 state funding programs, all 52 jurisdictions (294 human_verified /
73 listed), `site/data/state-funding/` + mirror
`data/registry/state-funding.json`; Grant Matrix `state_program`
layer +362 net (944 → 1,306; 13 URL collisions cross-referenced, 5
already in matrix). Ledger `funding_programs` + audit 064/065.
Detail: `docs/enterprise/STATE-FUNDING-DEPTH-2026-12-26.md`.
