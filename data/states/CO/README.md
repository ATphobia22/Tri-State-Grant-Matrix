# Colorado (CO) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/CO/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 64 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 21 — human_verified 12, connected 1, listed 7, unavailable 1
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_portal, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way, united_way_211, university_grants

## Grants / SPOC (EO 12372)
- EO 12372 non-participant — no SPOC; grants_spoc UNAVAILABLE honestly, state grants portal listed separately and not as a SPOC.

## How to read verification
- `human_verified` — official/organization page opened and identity/category confirmed 2026-12-25.
- `connected` — official page answered in registry verification pass; identity not fully human-reviewed.
- `listed` — found via search/directory/registry evidence, dated; page not opened this pass.
- `unavailable` — searched, no official source grounded; recorded honestly as UNAVAILABLE. Never a guessed URL.

Verification is source identity/category only — never proof of facilities, coverage, eligibility, deadlines, or amounts. No deadlines, amounts, or eligibility rules are recorded in this package; verify in the current official NOFO/program page. Human authority remains final: Evidence → Validation → Context → Analysis → Human Decision → Outcome.

## One Front Door
- Emergency: 911 · Crisis: 988 · Local help navigation: 211 (see united_way_211 source where registered; where UNAVAILABLE, dial 211 anyway and verify locally).

## Sources in this package
- [grants_spoc] UNAVAILABLE — UNAVAILABLE (unavailable, id `us-co-grants-spoc`)
- [emergency_management] Colorado Division of Homeland Security and Emergency Management — https://dhsem.colorado.gov/ (human_verified, id `us-co-emergency-management`)
- [housing_community] Colorado Division of Housing — https://doh.colorado.gov/ (human_verified, id `us-co-housing-community`)
- [transportation] Colorado Department of Transportation — https://www.codot.gov/ (human_verified, id `us-co-transportation`)
- [environment_water] Colorado Dept. of Public Health and Environment — https://cdphe.colorado.gov/ (human_verified, id `us-co-environment-water`)
- [agriculture] Colorado Department of Agriculture — https://ag.colorado.gov/ (human_verified, id `us-co-agriculture`)
- [education] Colorado Department of Education — https://www.cde.state.co.us/ (human_verified, id `us-co-education`)
- [health_human_services] Colorado Department of Human Services — https://cdhs.colorado.gov/ (human_verified, id `us-co-health-human-services`)
- [economic_development] Colorado Office of Economic Development and International Trade — https://choosecolorado.com/ (human_verified, id `us-co-economic-development`)
- [library_archives] Colorado State Archives — https://archives.colorado.gov/ (human_verified, id `us-co-library-archives`)
- [energy] Colorado Energy Office — https://energyoffice.colorado.gov/ (human_verified, id `us-co-energy`)
- [broadband] Colorado Broadband Office — https://broadband.colorado.gov/ (listed, id `us-co-broadband`)
- [governor_legislature] Colorado General Assembly — https://leg.colorado.gov/ (listed, id `us-co-governor-legislature`)
- [open_data] Colorado Information Marketplace — https://data.colorado.gov/ (connected, id `us-co-open-data`)
- [nonprofit_association] Colorado Nonprofit Association — https://coloradononprofits.org/ (listed, id `np-co-colorado-nonprofit-association`)
- [extension] Colorado State University Extension — https://extension.colostate.edu/ (listed, id `np-co-colorado-state-university-extension`)
- [university_grants] Colorado State University — https://www.colostate.edu/ (listed, id `np-co-colorado-state-university`)
- [community_foundation] The Denver Foundation — https://denverfoundation.org/our-grants-program/ (listed, id `np-co-the-denver-foundation`)
- [united_way] Mile High United Way — https://unitedwaydenver.org/ (listed, id `np-co-mile-high-united-way`)
- [grants_portal] Colorado Division of Local Government — Funding Opportunities / DLG Grants Portal — https://dlg.colorado.gov/funding-opportunities (human_verified, id `pkg-co-grants_portal-colorado-division-of-local-government-funding-opportunities-`)
- [united_way_211] 211 Colorado — https://www.211colorado.org/ (human_verified, id `pkg-co-united_way_211-211-colorado`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 08.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/CO/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
