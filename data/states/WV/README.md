# West Virginia (WV) — i-CARE GODFirst Edition state package

Complete four-file state package, built 2026-12-25 (Southeast regional builder), staged for
`ATphobia22/i-CARE-GODFirst-USA` at `data/states/WV/` mirroring the source-repo
(`ATphobia22/I-CARE-GODFirst`) package layout: `README.md`, `counties.json`, `sources.json`, `state.json`.

All are welcome. Faith is the charter, never a gate on who is served. Technology informs people;
it never silently governs them. Human authority remains final:
Evidence → Validation → Context → Analysis → Human Decision → Outcome.
One Front Door: emergencies 911 · crisis 988 · local help 211.

## Contents
- `state.json` — package metadata, counts, verification levels, provenance.
- `counties.json` — all 55 county-equivalents with Census GEOIDs
  (U.S. Census Bureau 2024 Gazetteer, via the live national geography registry;
  geography also records 439 places and 225 subdivisions for WV).
- `sources.json` — 20 sources: 14-category official state registry
  (grant portal/SPOC, emergency management, housing/CDBG, transportation, environment/water,
  agriculture, education, health/human services, economic development, library/archives, energy,
  broadband, governor/legislature, open data) + nonprofit/.edu layer
  (nonprofit association, Cooperative Extension, university, community foundation/United Way where registered)
  + southeast-builder additions opened live 2026-12-25.

## Verification (honest labels)
Levels: {'human_verified': 14, 'listed': 5, 'unavailable': 1}.
`human_verified` = official/organization page opened and identity/category confirmed.
`connected`/`listed` = registered from search/directory evidence, page not opened this pass.
`unavailable` = searched, not found, never guessed.
Listed/connected/human-verified is **never** proof of facilities, coverage, eligibility, amounts,
or deadlines. No deadlines, amounts, or eligibility rules are stated in this package;
verify every opportunity in its current official NOFO/guidelines before applying.

## Categories present
agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, open_data_agency, referral_211, transportation, university_grants

## Gaps (UNAVAILABLE)
- us-wv-open-data (open_data): Search 2026-12-25: portal directories state no general statewide portal; WV GIS Technical Center clearinghouse and WVDOT open data are topic-specific only. Listed as unavailable, not guessed. Listed/connected only - not proof of facilities, coverage, or eligibility.

## Provenance
- Live registry: https://tri-state-grant-matrix.pages.dev/data/national/sources/index.json
  (state shard 54.json + nonprofit-edu/54.json, as_of 2026-12-25), reused with stable IDs, deduped.
- Geography: Census 2024 Gazetteer shards data/national/54/ (counties/places/subdivisions).
- New southeast sources (opened live 2026-12-25): se-wv-west-virginia-211, se-wv-dep-data-center.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/WV/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
