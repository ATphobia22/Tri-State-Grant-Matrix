# Wyoming (WY) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/WY/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 23 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 20 — human_verified 13, connected 0, listed 3, unavailable 4
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, grants_spoc_note, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way, university_grants

## Grants / SPOC (EO 12372)
- EO 12372 non-participant — no SPOC; grants_spoc UNAVAILABLE honestly.

## How to read verification
- `human_verified` — official/organization page opened and identity/category confirmed 2026-12-25.
- `connected` — official page answered in registry verification pass; identity not fully human-reviewed.
- `listed` — found via search/directory/registry evidence, dated; page not opened this pass.
- `unavailable` — searched, no official source grounded; recorded honestly as UNAVAILABLE. Never a guessed URL.

Verification is source identity/category only — never proof of facilities, coverage, eligibility, deadlines, or amounts. No deadlines, amounts, or eligibility rules are recorded in this package; verify in the current official NOFO/program page. Human authority remains final: Evidence → Validation → Context → Analysis → Human Decision → Outcome.

## One Front Door
- Emergency: 911 · Crisis: 988 · Local help navigation: 211 (see united_way_211 source where registered; where UNAVAILABLE, dial 211 anyway and verify locally).

## Sources in this package
- [grants_spoc] UNAVAILABLE — UNAVAILABLE (unavailable, id `us-wy-grants-spoc`)
- [emergency_management] Wyoming Office of Homeland Security — https://hls.wyo.gov/ (human_verified, id `us-wy-emergency-management`)
- [housing_community] Wyoming Community Development Authority — https://www.wyomingcda.com/ (human_verified, id `us-wy-housing-community`)
- [transportation] Wyoming Department of Transportation — https://www.dot.state.wy.us/ (human_verified, id `us-wy-transportation`)
- [environment_water] Wyoming Department of Environmental Quality — https://deq.wyoming.gov/ (human_verified, id `us-wy-environment-water`)
- [agriculture] Wyoming Department of Agriculture — https://agriculture.wy.gov/ (human_verified, id `us-wy-agriculture`)
- [education] Wyoming Department of Education — https://edu.wyoming.gov/ (human_verified, id `us-wy-education`)
- [health_human_services] Wyoming Department of Health — https://health.wyo.gov/ (human_verified, id `us-wy-health-human-services`)
- [economic_development] Wyoming Business Council — https://www.wyomingbusiness.org/ (human_verified, id `us-wy-economic-development`)
- [library_archives] Wyoming State Library — https://library.wyo.gov/ (human_verified, id `us-wy-library-archives`)
- [energy] Wyoming Energy Authority — https://www.wyoenergy.org/ (human_verified, id `us-wy-energy`)
- [broadband] Wyoming Business Council (Broadband Program) — https://www.wyomingbusiness.org/ (human_verified, id `us-wy-broadband`)
- [governor_legislature] Office of the Governor of Wyoming — https://governor.wyo.gov/ (human_verified, id `us-wy-governor-legislature`)
- [open_data] UNAVAILABLE — UNAVAILABLE (unavailable, id `us-wy-open-data`)
- [nonprofit_association] Wyoming Nonprofit Network — https://wynonprofit.org/ (listed, id `np-wy-wyoming-nonprofit-network`)
- [extension] University of Wyoming Extension — https://www.uwyo.edu/uwe/ (listed, id `np-wy-university-of-wyoming-extension`)
- [university_grants] University of Wyoming — https://www.uwyo.edu/ (listed, id `np-wy-university-of-wyoming`)
- [community_foundation] Wyoming Community Foundation — https://wycf.org/grants-scholarships/grants/grant-faqs (human_verified, id `pkg-wy-community_foundation-wyoming-community-foundation`)
- [united_way] UNAVAILABLE — UNAVAILABLE (unavailable, id `pkg-wy-united_way-unavailable`)
- [grants_spoc_note] UNAVAILABLE — UNAVAILABLE (unavailable, id `pkg-wy-grants_spoc_note-unavailable`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 56.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/WY/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
