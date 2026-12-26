# United States Grant Matrix module

**i-CARE GODFirst Edition** — God First · Love · Grace · Mercy.
Anthony directive, 2026-12-25: the curated catalog becomes part of the
**United States Grant Matrix** module inside the national platform —
all states in it, for every county, township, and city.

Live module: `site/us-grant-matrix.html`
Data: `site/data/us-grant-matrix/` (`index.json`, `federal.json`,
`states/<FIPS>.json` ×52, `manifest.json` with SHA-256 per file)
Builder: `scripts/national/build_us_grant_matrix.py`

## Layers (one matrix, provenance-labeled)

| Layer | Source | Records (2026-12-25) |
|---|---|---|
| `federal_opportunity` | Grants.gov discovery snapshot, deduped by opportunity id, status computed from published close date | 81 |
| `connector_opportunity` | `site/data/connectors/*.json` 6h snapshots when committed; absent = reported in index, never faked | 0 at first build |
| `federal_pathway` | Federal lighthouse registry | 34 |
| `state_pathway` | State lighthouse registry, 14 categories × 52 states/DC/PR, refresh cadence + computed next-check | 728 (26 UNAVAILABLE) |
| `curated_program` | 101-program catalog retained as verified-depth subset, scope-tagged FED/IN/IL/KY and integrated into the same filter | 101 |
| `state_program` | State funding programs researched 2026-12-26 (`site/data/state-funding/<XX>.json`, 367 across 52 jurisdictions, 294 human_verified / 73 listed; 5 already in matrix, not duplicated) | 362 |

Total matrix records at first build: **944**. After state funding depth (2026-12-26): **1,306**.

## Honesty rules

- Listed/connected is not verified facilities, coverage, or
  eligibility. A catalog or API success proves nothing about
  eligibility — verify in the current NOFO / agency guidance.
- Pathway records carry **no deadline or amount** unless an official
  source published one in the curated catalog. Cadence/next-check
  dates are computed check schedules, labeled as such.
- Eligibility shown is examples only. `eligibility_verified` is
  always `false` in generated records and Worker routes.
- Missing sources stay UNAVAILABLE with their search notes.
- State funding depth landed 2026-12-26 for all 52 jurisdictions
  (367 programs; see `docs/enterprise/STATE-FUNDING-DEPTH-2026-12-26.md`).
  Funding type is labeled grant vs revolving loan (SRF is a loan);
  missing deadline is UNAVAILABLE + cadence. 73 listed records await
  a successful official-page re-open.

## UI

State selector (All / Federal / 52 states), category filter, search,
opportunities-first / deadline / title sort, county-township-city
entry via state geography shards + dashboard, 120-unit mapped
picker retained on the home page. Snapshot-first; the Worker
`/v1/usa/{state}/opportunities` route is checked live when a state
is selected, with honest snapshot fallback.

## Regeneration

```bash
python3 scripts/national/build_us_grant_matrix.py --root .
```

Inputs: `site/data/catalog.json`, `site/data/discovery.json`,
`site/data/national/states.json`,
`site/data/national/sources/{index,federal,<fips>}.json`,
`site/data/state-funding/<XX>.json` (built by
`scripts/national/build_state_funding.py` from
`data/registry/state-funding-source.json`), optional
`site/data/connectors/*.json`. The 6-hour USA source refresh can
regenerate after connector snapshots land.
