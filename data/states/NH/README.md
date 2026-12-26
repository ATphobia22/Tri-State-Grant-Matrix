# New Hampshire (NH) — i-CARE GODFirst Edition state package

Four-file package: `README.md`, `state.json`, `counties.json`, `sources.json`.
Built 2026-12-25. NOT PUSHED — staged for Anthony's review.

- County-equivalents (Census 2024 Gazetteer): 10
- Sources: 19 (human_verified=12, listed=6, unavailable=1)
- Categories: agriculture, broadband, community_foundation, economic_development, education, emergency_management, energy, environment_water, extension, governor_legislature, grants_spoc, health_human_services, housing_community, library_archives, nonprofit_association, open_data, transportation, university_grants
- UNAVAILABLE categories: open_data
- New supplemental sources added 2026-12-25: us-nh-open-data-geodata-portal

Reuse (dedupe by stable ID): live registry
https://tri-state-grant-matrix.pages.dev/data/national/sources/33.json +
nonprofit-edu/33.json + geography data/national/33/counties.json.

Evidence rule: human_verified only where an official page was opened confirming
identity/category (registry verification records travel with each entry);
otherwise connected/listed. Missing = UNAVAILABLE, never invented.
No deadlines, amounts, or eligibility are asserted in this package.
Listed/connected/human-verified is source identity only — not proof of
facilities, coverage, or government-program eligibility. Confirm in the
current official NOFO. Human authority final:
Evidence → Validation → Context → Analysis → Human Decision → Outcome.


## Integration note (2026-12-25)
Normalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/NH/`. Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.
