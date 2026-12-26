# Utah (UT) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/UT/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 29 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 20 — human_verified 13, connected 1, listed 6, unavailable 0
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way, united_way_211, university_grants

## Grants / SPOC (EO 12372)
- Participates in EO 12372 (SPOC registered).

## How to read verification
- `human_verified` — official/organization page opened and identity/category confirmed 2026-12-25.
- `connected` — official page answered in registry verification pass; identity not fully human-reviewed.
- `listed` — found via search/directory/registry evidence, dated; page not opened this pass.
- `unavailable` — searched, no official source grounded; recorded honestly as UNAVAILABLE. Never a guessed URL.

Verification is source identity/category only — never proof of facilities, coverage, eligibility, deadlines, or amounts. No deadlines, amounts, or eligibility rules are recorded in this package; verify in the current official NOFO/program page. Human authority remains final: Evidence → Validation → Context → Analysis → Human Decision → Outcome.

## One Front Door
- Emergency: 911 · Crisis: 988 · Local help navigation: 211 (see united_way_211 source where registered; where UNAVAILABLE, dial 211 anyway and verify locally).

## Sources in this package
- [grants_spoc] Utah State Clearinghouse, Governor's Office of Planning and Budget — https://gopb.utah.gov/funding-resources/ (human_verified, id `us-ut-grants-spoc`)
- [emergency_management] Utah Division of Emergency Management — https://dem.utah.gov/ (human_verified, id `us-ut-emergency-management`)
- [housing_community] Utah Housing Corporation — https://www.utahhousingcorp.org/ (listed, id `us-ut-housing-community`)
- [transportation] Utah Department of Transportation — https://www.udot.utah.gov/ (human_verified, id `us-ut-transportation`)
- [environment_water] Utah Department of Environmental Quality — https://deq.utah.gov/ (human_verified, id `us-ut-environment-water`)
- [agriculture] Utah Department of Agriculture and Food — https://ag.utah.gov/ (human_verified, id `us-ut-agriculture`)
- [education] Utah State Board of Education — https://schools.utah.gov/ (human_verified, id `us-ut-education`)
- [health_human_services] Utah Department of Health and Human Services — https://dhhs.utah.gov/ (human_verified, id `us-ut-health-human-services`)
- [economic_development] Governor's Office of Economic Opportunity — https://business.utah.gov/ (human_verified, id `us-ut-economic-development`)
- [library_archives] Utah State Library — https://library.utah.gov/ (human_verified, id `us-ut-library-archives`)
- [energy] Utah Office of Energy Development — https://www.utah.gov/energy/ (human_verified, id `us-ut-energy`)
- [broadband] Utah Broadband Center — https://broadband.utah.gov/ (human_verified, id `us-ut-broadband`)
- [governor_legislature] Office of the Governor of Utah — https://governor.utah.gov/ (human_verified, id `us-ut-governor-legislature`)
- [open_data] Utah Open Data Catalog — https://opendata.utah.gov/ (connected, id `us-ut-open-data`)
- [nonprofit_association] Utah Nonprofits Association — https://utahnonprofits.org/ (listed, id `np-ut-utah-nonprofits-association`)
- [extension] Utah State University Extension — https://extension.usu.edu/ (listed, id `np-ut-utah-state-university-extension`)
- [university_grants] Utah State University — https://www.usu.edu/ (listed, id `np-ut-utah-state-university`)
- [united_way] United Way of Salt Lake — https://uw.org/about-us/ (listed, id `np-ut-united-way-of-salt-lake`)
- [united_way_211] 211 Utah (United Way of Salt Lake / United Ways of Utah) — https://uw.org/basic-needs/ (human_verified, id `pkg-ut-united_way_211-211-utah-united-way-of-salt-lake-united-ways-of-utah`)
- [community_foundation] Community Foundation of Utah — https://www.utahcf.org (listed, id `pkg-ut-community_foundation-community-foundation-of-utah`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 49.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/UT/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
