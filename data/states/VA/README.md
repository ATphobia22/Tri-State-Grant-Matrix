# Virginia (VA) — i-CARE GODFirst Edition state package

Complete four-file state package, built 2026-12-25 (Southeast regional builder), staged for
`ATphobia22/i-CARE-GODFirst-USA` at `data/states/VA/` mirroring the source-repo
(`ATphobia22/I-CARE-GODFirst`) package layout: `README.md`, `counties.json`, `sources.json`, `state.json`.

All are welcome. Faith is the charter, never a gate on who is served. Technology informs people;
it never silently governs them. Human authority remains final:
Evidence → Validation → Context → Analysis → Human Decision → Outcome.
One Front Door: emergencies 911 · crisis 988 · local help 211.

## Contents
- `state.json` — package metadata, counts, verification levels, provenance.
- `counties.json` — all 133 county-equivalents with Census GEOIDs
  (U.S. Census Bureau 2024 Gazetteer, via the live national geography registry;
  geography also records 688 places and 552 subdivisions for VA).
- `sources.json` — 19 sources: 14-category official state registry
  (grant portal/SPOC, emergency management, housing/CDBG, transportation, environment/water,
  agriculture, education, health/human services, economic development, library/archives, energy,
  broadband, governor/legislature, open data) + nonprofit/.edu layer
  (nonprofit association, Cooperative Extension, university, community foundation/United Way where registered)
  + southeast-builder additions opened live 2026-12-25.

## Verification (honest labels)
Levels: {'human_verified': 16, 'listed': 3}.
`human_verified` = official/organization page opened and identity/category confirmed.
`connected`/`listed` = registered from search/directory evidence, page not opened this pass.
`unavailable` = searched, not found, never guessed.
Listed/connected/human-verified is **never** proof of facilities, coverage, eligibility, amounts,
or deadlines. No deadlines, amounts, or eligibility rules are stated in this package;
verify every opportunity in its current official NOFO/guidelines before applying.

## Categories present
agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way, university_grants

## Gaps (UNAVAILABLE)
- None in the 14-category registry for this state. Community-foundation/United Way/211 depth beyond the listed entries remains partial and regional; absence here is not absence in the state.

## Provenance
- Live registry: https://tri-state-grant-matrix.pages.dev/data/national/sources/index.json
  (state shard 51.json + nonprofit-edu/51.json, as_of 2026-12-25), reused with stable IDs, deduped.
- Geography: Census 2024 Gazetteer shards data/national/51/ (counties/places/subdivisions).
- New southeast sources (opened live 2026-12-25): se-va-community-foundation-greater-richmond, se-va-united-way-greater-richmond-petersburg.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/VA/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
