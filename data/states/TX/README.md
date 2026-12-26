# Texas (TX) — i-CARE GODFirst Edition state package

Four-file package staged 2026-12-25 for `data/states/TX/` (README.md, state.json, counties.json, sources.json). Not pushed — staging only.

## Counts (observed in this package)
- Counties / county-equivalents: 254 (U.S. Census Bureau 2024 Gazetteer, OBSERVED; GEOIDs included)
- Sources: 20 — human_verified 15, connected 0, listed 4, unavailable 1
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_portal, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, united_way_211, university_grants

## Grants / SPOC (EO 12372)
- EO 12372 non-participating — no SPOC; grants_spoc UNAVAILABLE honestly.

## How to read verification
- `human_verified` — official/organization page opened and identity/category confirmed 2026-12-25.
- `connected` — official page answered in registry verification pass; identity not fully human-reviewed.
- `listed` — found via search/directory/registry evidence, dated; page not opened this pass.
- `unavailable` — searched, no official source grounded; recorded honestly as UNAVAILABLE. Never a guessed URL.

Verification is source identity/category only — never proof of facilities, coverage, eligibility, deadlines, or amounts. No deadlines, amounts, or eligibility rules are recorded in this package; verify in the current official NOFO/program page. Human authority remains final: Evidence → Validation → Context → Analysis → Human Decision → Outcome.

## One Front Door
- Emergency: 911 · Crisis: 988 · Local help navigation: 211 (see united_way_211 source where registered; where UNAVAILABLE, dial 211 anyway and verify locally).

## Sources in this package
- [grants_spoc] No Texas SPOC — EO 12372 non-participating — UNAVAILABLE (unavailable, id `us-tx-grants-spoc`)
- [emergency_management] Texas Division of Emergency Management (TDEM) — https://tdem.texas.gov/ (human_verified, id `us-tx-emergency-management`)
- [housing_community] Texas Department of Housing and Community Affairs (TDHCA) — https://www.tdhca.texas.gov/ (human_verified, id `us-tx-housing-community`)
- [transportation] Texas Department of Transportation (TxDOT) — https://www.txdot.gov/ (human_verified, id `us-tx-transportation`)
- [environment_water] Texas Commission on Environmental Quality (TCEQ) — https://www.tceq.texas.gov/ (human_verified, id `us-tx-environment-water`)
- [agriculture] Texas Department of Agriculture — https://texasagriculture.gov/ (human_verified, id `us-tx-agriculture`)
- [education] Texas Education Agency (TEA) — https://tea.texas.gov/ (human_verified, id `us-tx-education`)
- [health_human_services] Texas Health and Human Services Commission (HHSC) — https://www.hhs.texas.gov/ (human_verified, id `us-tx-health-human-services`)
- [economic_development] Texas Economic Development & Tourism Office (Office of the Governor) — https://gov.texas.gov/business (human_verified, id `us-tx-economic-development`)
- [library_archives] Texas State Library and Archives Commission (TSLAC) — https://www.tsl.texas.gov/ (human_verified, id `us-tx-library-archives`)
- [energy] State Energy Conservation Office (SECO), Texas Comptroller — https://comptroller.texas.gov/programs/seco (human_verified, id `us-tx-energy`)
- [broadband] Texas Broadband Development Office (BDO), Texas Comptroller — https://comptroller.texas.gov/programs/broadband (human_verified, id `us-tx-broadband`)
- [governor_legislature] Office of the Governor of Texas — https://gov.texas.gov/ (human_verified, id `us-tx-governor-legislature`)
- [open_data] Texas Open Data Portal (data.texas.gov), Texas Department of Information Resources — https://data.texas.gov/ (human_verified, id `us-tx-open-data`)
- [nonprofit_association] Nonprofit Austin — https://nonprofitaustin.org/ (listed, id `np-tx-nonprofit-austin`)
- [extension] Texas A&M AgriLife Extension Service — https://agrilifeextension.tamu.edu/ (listed, id `np-tx-texas-a-m-agrilife-extension-service`)
- [university_grants] Texas A&M University — https://www.tamu.edu/ (listed, id `np-tx-texas-a-m-university`)
- [community_foundation] Communities Foundation of Texas — https://www.cftexas.org/about-cft/ (human_verified, id `pkg-tx-community_foundation-communities-foundation-of-texas`)
- [grants_portal] Texas Governor's Public Safety Office — eGrants — https://gov.texas.gov/organization/cjd (human_verified, id `pkg-tx-grants_portal-texas-governor-s-public-safety-office-egrants`)
- [united_way_211] 211 Texas / United Way Helpline — https://211texas.org/ (listed, id `pkg-tx-united_way_211-211-texas-united-way-helpline`)

## Provenance
- Official registry: live https://tri-state-grant-matrix.pages.dev/data/national/sources/ shard 48.json (as_of 2026-12-25) with 2026-12-25 verification-pass levels/evidence applied.
- Nonprofit/.edu: nonprofit-edu registry (201 entries, as_of 2026-12-25), state slice reused at listed level unless superseded by an opened page above.
- Geography: Census 2024 Gazetteer counties shard; derived GEOID parsing labeled in source metadata.
- New gap-fillers: browser.search + browser.open 2026-12-25 (see each entry's discovered_via/verification).
- Template note: four-file layout mirrors source repo data/states/<ST>/; exact template file bodies were UNAVAILABLE this pass (GitHub MCP HTTP 429 hard stop after directory listings), so schema follows the live registry/geography schemas — reconcile keys against a complete example (e.g. IN) before merge.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/TX/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
