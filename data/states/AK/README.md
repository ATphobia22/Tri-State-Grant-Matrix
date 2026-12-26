# Alaska state data package

**State:** Alaska (AK; FIPS 02) | **Counties:** 30 | **Vintage:** Census BAS27 2026-11-30
**Sources:** 24 (13 human_verified, 1 connected, 10 listed) | **Package assembled:** 2026-12-25

## Lighthouses & positive resources
- **Alaska 211 / state 211 entry in sources.json** — Dial 211 for community resources. Confirm local coverage at time of referral.
- USDA Community Facilities, Grants.gov, 988, 211.org national locator.
- Official state sources by category (grant/SPOC, emergency management, housing, transportation, environment/water, agriculture, education, health, economic development, library/archives, energy, broadband, governor, open data) plus nonprofit/education sources (nonprofit association, Cooperative Extension, university, community foundation, United Way) are catalogued in `sources.json` with `category` and `verification_level` per entry.
- Categories present: agriculture, broadband, community_foundation, crisis, economic_development, education, emergency_management, energy, environment_water, extension, federal_grants, geography, governor_legislature, health_human_services, housing_community, library_archives, nonprofit_association, open_data, state_211, transportation, united_way, university_grants.

## UNAVAILABLE gaps
- **grants_spoc**: UNAVAILABLE — OMB EO 12372 SPOC list (July 2026, via DOJ OJP) does not list this jurisdiction; it has chosen not to participate and has no SPOC. Searched official portals and browser.search 2026-12-25.

## Provenance
- County GEOIDs: Census BAS27 snapshot (state.json `source_url`), cross-checked deduped against the live geography registry at https://tri-state-grant-matrix.pages.dev/data/national/02/counties.json (2024 Gazetteer, as_of 2026-12-25).
- State/nonprofit sources reused deduped from the live registry `sources/02.json` and `sources/nonprofit-edu/02.json` (as_of 2026-12-25), plus new official sources opened 2026-12-25 and marked `human_verified` in `sources.json` notes.
- `human_verified` means the official page was opened and identity/category confirmed only. `connected`/`listed` entries were not re-opened this pass.

## Evidence boundaries
County GEOIDs are reference only. No facilities or service gaps inferred. Independent verification required. Confirm local 211 coverage at time of referral. No deadlines, amounts, or eligibility are stated in this package; confirm on each official source page. Essential help is never conditional on belief.

*We love our communities. We love GOD.*


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/AK/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
