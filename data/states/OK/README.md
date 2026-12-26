# Oklahoma (OK) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/OK/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 77 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 19 — human_verified 6, connected 1, listed 12, unavailable 0
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way_211, university_grants

## Grants / SPOC (EO 12372)
- Registry lists Secretary of Budget as SPOC per Oklahoma EO 2019-40 at listed level; Oklahoma does not appear on the OMB July 2026 SPOC list found in search — discrepancy flagged, verify before relying.

## How to read verification
- `human_verified` — official/organization page opened and identity/category confirmed 2026-12-25.
- `connected` — official page answered in registry verification pass; identity not fully human-reviewed.
- `listed` — found via search/directory/registry evidence, dated; page not opened this pass.
- `unavailable` — searched, no official source grounded; recorded honestly as UNAVAILABLE. Never a guessed URL.

Verification is source identity/category only — never proof of facilities, coverage, eligibility, deadlines, or amounts. No deadlines, amounts, or eligibility rules are recorded in this package; verify in the current official NOFO/program page. Human authority remains final: Evidence → Validation → Context → Analysis → Human Decision → Outcome.

## One Front Door
- Emergency: 911 · Crisis: 988 · Local help navigation: 211 (see united_way_211 source where registered; where UNAVAILABLE, dial 211 anyway and verify locally).

## Sources in this package
- [grants_spoc] Oklahoma Secretary of Budget (SPOC per Executive Order 2019-40) — https://oklahoma.gov/governor (listed, id `us-ok-grants-spoc`)
- [emergency_management] Oklahoma Department of Emergency Management (OEM) — https://oklahoma.gov/oem.html (connected, id `us-ok-emergency-management`)
- [housing_community] Oklahoma Housing Finance Agency (OHFA) — https://www.ohfa.org/ (listed, id `us-ok-housing-community`)
- [transportation] Oklahoma Department of Transportation (ODOT) — https://oklahoma.gov/odot.html (listed, id `us-ok-transportation`)
- [environment_water] Oklahoma Department of Environmental Quality (DEQ) — https://www.deq.ok.gov/ (listed, id `us-ok-environment-water`)
- [agriculture] Oklahoma Department of Agriculture, Food and Forestry (ODAFF) — https://ag.ok.gov/ (listed, id `us-ok-agriculture`)
- [education] Oklahoma State Department of Education (OSDE) — https://oklahoma.gov/education.html (listed, id `us-ok-education`)
- [health_human_services] Oklahoma Human Services (OKDHS) — https://oklahoma.gov/okdhs.html (listed, id `us-ok-health-human-services`)
- [economic_development] Oklahoma Department of Commerce — https://www.okcommerce.gov/ (human_verified, id `us-ok-economic-development`)
- [library_archives] Oklahoma Department of Libraries (ODL) — https://oklahoma.gov/libraries.html (human_verified, id `us-ok-library-archives`)
- [energy] Oklahoma Corporation Commission (OCC) — https://oklahoma.gov/occ.html (human_verified, id `us-ok-energy`)
- [broadband] Oklahoma Broadband Office (OBO) — https://broadband.ok.gov/ (human_verified, id `us-ok-broadband`)
- [governor_legislature] Office of the Governor of Oklahoma — https://oklahoma.gov/governor (listed, id `us-ok-governor-legislature`)
- [open_data] Oklahoma's Open Data (data.ok.gov) — https://data.ok.gov/ (human_verified, id `us-ok-open-data`)
- [nonprofit_association] Oklahoma Center for Nonprofits — https://okcnp.org/ (listed, id `np-ok-oklahoma-center-for-nonprofits`)
- [extension] Oklahoma State University Extension — https://extension.okstate.edu/ (listed, id `np-ok-oklahoma-state-university-extension`)
- [university_grants] Oklahoma State University — https://go.okstate.edu/ (listed, id `np-ok-oklahoma-state-university`)
- [united_way_211] United Way of Central Oklahoma — 211: Immediate Help (2-1-1 Oklahoma / HeartLine) — https://unitedwayokc.org/211-immediate-help/ (human_verified, id `pkg-ok-united_way_211-united-way-of-central-oklahoma-211-immediate-help-2-1-1-okla`)
- [community_foundation] Oklahoma City Community Foundation — https://www.occf.org (listed, id `pkg-ok-community_foundation-oklahoma-city-community-foundation`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 40.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/OK/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
