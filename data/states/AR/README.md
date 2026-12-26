# Arkansas (AR) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/AR/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 75 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 20 — human_verified 13, connected 0, listed 7, unavailable 0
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
- [grants_spoc] Arkansas DFA Office of Intergovernmental Services (IGS) — State Clearinghouse / SPOC — https://www.dfa.arkansas.gov/office/office-of-state-controller/grants-administration/ (human_verified, id `us-ar-grants-spoc`)
- [emergency_management] Arkansas Division of Emergency Management (ADEM) — https://dps.arkansas.gov/emergency-management/adem/ (human_verified, id `us-ar-emergency-management`)
- [housing_community] Arkansas Development Finance Authority (ADFA) — https://adfa.arkansas.gov/ (listed, id `us-ar-housing-community`)
- [transportation] Arkansas Department of Transportation (ARDOT) — https://ardot.gov/ (listed, id `us-ar-transportation`)
- [environment_water] Arkansas Department of Energy and Environment (E&E) — https://ee.arkansas.gov/ (listed, id `us-ar-environment-water`)
- [agriculture] Arkansas Department of Agriculture — https://agriculture.arkansas.gov/ (human_verified, id `us-ar-agriculture`)
- [education] Arkansas Department of Education, Division of Elementary and Secondary Education (DESE) — https://dese.ade.arkansas.gov/ (human_verified, id `us-ar-education`)
- [health_human_services] Arkansas Department of Health (ADH) — https://healthy.arkansas.gov/ (human_verified, id `us-ar-health-human-services`)
- [economic_development] Arkansas Economic Development Commission (AEDC) — https://www.arkansasedc.com/ (human_verified, id `us-ar-economic-development`)
- [library_archives] Arkansas State Library — https://library.arkansas.gov/ (human_verified, id `us-ar-library-archives`)
- [energy] Arkansas Public Service Commission (APSC) — https://apsc.arkansas.gov/ (human_verified, id `us-ar-energy`)
- [broadband] Arkansas State Broadband Office (ARConnect) — https://broadband.arkansas.gov/ (human_verified, id `us-ar-broadband`)
- [governor_legislature] Office of the Governor of Arkansas — https://governor.arkansas.gov/ (human_verified, id `us-ar-governor-legislature`)
- [open_data] Arkansas GIS Hub (Arkansas Spatial Data Infrastructure Portal) — https://gis.arkansas.gov/ (human_verified, id `us-ar-open-data`)
- [nonprofit_association] University of Arkansas-Fort Smith Center for Economic Development — https://uafs.edu/ (listed, id `np-ar-university-of-arkansas-fort-smith-center-for-economic-develo`)
- [extension] University of Arkansas Cooperative Extension Service — https://www.uaex.uada.edu/ (listed, id `np-ar-university-of-arkansas-cooperative-extension-service`)
- [university_grants] University of Arkansas — https://www.uark.edu/ (listed, id `np-ar-university-of-arkansas`)
- [united_way] Heart of Arkansas United Way — https://heartaruw.org/ (listed, id `np-ar-heart-of-arkansas-united-way`)
- [community_foundation] Arkansas Community Foundation — https://www.arcf.org/apply/nonprofits/ (human_verified, id `pkg-ar-community_foundation-arkansas-community-foundation`)
- [united_way_211] Arkansas 2-1-1 (via Arkansas.gov *11 Services) — https://portal.arkansas.gov/11-services/ (human_verified, id `pkg-ar-united_way_211-arkansas-2-1-1-via-arkansas-gov-11-services`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 05.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/AR/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
