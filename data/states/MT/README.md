# Montana (MT) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/MT/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 56 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 20 — human_verified 7, connected 0, listed 11, unavailable 2
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_portal, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way, university_grants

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
- [grants_spoc] UNAVAILABLE — UNAVAILABLE (unavailable, id `us-mt-grants-spoc`)
- [emergency_management] Montana Disaster and Emergency Services — https://des.mt.gov/ (listed, id `us-mt-emergency-management`)
- [housing_community] Montana Housing (Dept. of Commerce) — https://commerce.mt.gov/housing/ (listed, id `us-mt-housing-community`)
- [transportation] Montana Department of Transportation — https://www.mdt.mt.gov/ (listed, id `us-mt-transportation`)
- [environment_water] Montana Department of Environmental Quality — https://deq.mt.gov/ (listed, id `us-mt-environment-water`)
- [agriculture] Montana Department of Agriculture — https://agr.mt.gov/ (listed, id `us-mt-agriculture`)
- [education] Montana Office of Public Instruction — https://opi.mt.gov/ (listed, id `us-mt-education`)
- [health_human_services] Montana Dept. of Public Health and Human Services — https://dphhs.mt.gov/ (listed, id `us-mt-health-human-services`)
- [economic_development] Montana Department of Commerce — https://commerce.mt.gov/ (listed, id `us-mt-economic-development`)
- [library_archives] Montana State Library — https://msl.mt.gov/ (human_verified, id `us-mt-library-archives`)
- [energy] Montana DEQ Energy — https://deq.mt.gov/energy/ (human_verified, id `us-mt-energy`)
- [broadband] ConnectMT Broadband Program — https://doa.mt.gov/ConnectMT/ (human_verified, id `us-mt-broadband`)
- [governor_legislature] Office of the Governor of Montana — https://governor.mt.gov/ (human_verified, id `us-mt-governor-legislature`)
- [open_data] Montana Open Data — https://data.mt.gov/ (human_verified, id `us-mt-open-data`)
- [nonprofit_association] Montana Nonprofit Association — https://www.mtnonprofit.org/ (listed, id `np-mt-montana-nonprofit-association`)
- [extension] Montana State University Extension — https://msuextension.org/ (listed, id `np-mt-montana-state-university-extension`)
- [university_grants] Montana State University — https://www.montana.edu/ (listed, id `np-mt-montana-state-university`)
- [community_foundation] Montana Community Foundation — https://mtcf.org/about/about-us (human_verified, id `pkg-mt-community_foundation-montana-community-foundation`)
- [grants_portal] Montana Department of Commerce — CDBG Planning Activities / Montana Grants and Loans Portal — https://commerce.mt.gov/Infrastructure-Planning/Programs-and-Services/Community-Development-Block-Grant/Planning-Activities (human_verified, id `pkg-mt-grants_portal-montana-department-of-commerce-cdbg-planning-activities-mont`)
- [united_way] UNAVAILABLE — UNAVAILABLE (unavailable, id `pkg-mt-united_way-unavailable`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 30.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/MT/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
