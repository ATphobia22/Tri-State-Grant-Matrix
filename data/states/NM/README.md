# New Mexico (NM) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/NM/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 33 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 19 — human_verified 12, connected 1, listed 6, unavailable 0
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way_211, university_grants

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
- [grants_spoc] NM DFA Federal Grants Bureau (SPOC / Federal Funds Clearinghouse) — https://www.nmdfa.state.nm.us/financial-control/federal-award-administration/federal-grants-bureau/ (connected, id `us-nm-grants-spoc`)
- [emergency_management] NM Department of Homeland Security and Emergency Management — https://www.nmdhsem.org/ (human_verified, id `us-nm-emergency-management`)
- [housing_community] Housing New Mexico (Mortgage Finance Authority) — https://housingnm.org/ (human_verified, id `us-nm-housing-community`)
- [transportation] New Mexico Department of Transportation — https://www.dot.nm.gov/ (human_verified, id `us-nm-transportation`)
- [environment_water] New Mexico Environment Department — https://www.env.nm.gov/ (human_verified, id `us-nm-environment-water`)
- [agriculture] New Mexico Department of Agriculture — https://www.nmda.nmsu.edu/ (listed, id `us-nm-agriculture`)
- [education] New Mexico Public Education Department — https://ped.nm.gov/ (listed, id `us-nm-education`)
- [health_human_services] New Mexico Department of Health — https://www.nmhealth.org/ (human_verified, id `us-nm-health-human-services`)
- [economic_development] New Mexico Economic Development Department — https://edd.newmexico.gov/ (human_verified, id `us-nm-economic-development`)
- [library_archives] NM State Records Center and Archives — https://www.srca.nm.gov/ (human_verified, id `us-nm-library-archives`)
- [energy] NM Energy, Minerals and Natural Resources Department — https://www.emnrd.nm.gov/ (human_verified, id `us-nm-energy`)
- [broadband] NM Office of Broadband Access and Expansion (Connect NM) — https://connect.nm.gov/ (human_verified, id `us-nm-broadband`)
- [governor_legislature] Office of the Governor of New Mexico — https://www.governor.state.nm.us/ (human_verified, id `us-nm-governor-legislature`)
- [open_data] New Mexico Sunshine Portal — https://ssp.nm.gov/ (human_verified, id `us-nm-open-data`)
- [nonprofit_association] New Mexico Thrives — https://www.nmthrives.org/ (listed, id `np-nm-new-mexico-thrives`)
- [extension] New Mexico State University Extension — https://extension.nmsu.edu/ (listed, id `np-nm-new-mexico-state-university-extension`)
- [university_grants] New Mexico State University — https://www.nmsu.edu/ (listed, id `np-nm-new-mexico-state-university`)
- [community_foundation] New Mexico Foundation (New Mexico Community Foundation) — https://nmcf.org/history/ (listed, id `np-nm-new-mexico-foundation-new-mexico-community-foundation`)
- [united_way_211] United Way of North Central New Mexico — 211 Helpline — https://uwncnm.org/211-can-help/ (human_verified, id `pkg-nm-united_way_211-united-way-of-north-central-new-mexico-211-helpline`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 35.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/NM/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
