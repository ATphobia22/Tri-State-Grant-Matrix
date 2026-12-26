# i-CARE GODFirst Edition Dashboard

`site/dashboard.html` implements Anthony's 2026-12-25 reference design
("i-CARE GODFirst Edition — National Community Care & Grant Development Platform") as a
complete working page wired to live registry data. No mock data, no stubs.

## Design mapping (reference → implementation)

| Reference panel | Implementation |
|---|---|
| Header + Live Integrations badge | Counts computed from `sources/index.json` at load |
| Left sidebar + state selector | All 52 states/DC/PR from Census `states.json`; default Indiana, `#GA` deep link works for every state |
| One Front Door 911/988/211 | tel: cards; 988 (SAMHSA/FCC) and 211 (United Way) facts verified 2026-12-25 |
| Verified Beacon Locations | Registry beacons per state with per-entry verification level; "Human-verified" only where a person checked the official source |
| Grants.gov Live Opportunities | Real `data/discovery.json` snapshot, deduplicated, status computed from close date, last-checked shown |
| Key State Grant Deadlines | Catalog deadlines (IN/KY/IL + federal); Georgia GEFA/DCA verified on official pages 2026-12-25; other states UNAVAILABLE + beacons, never invented |
| ER diagram | Accessible HTML entity cards (Jurisdiction, Beacon, Coverage, Project, CrisisObservation, FundingProgram, FundingOpportunity, SourceEvidence) matching connector target tables |
| Grants.gov Integration (Secure) | Honest status: public discovery snapshot, no key in browser, refresh + SourceEvidence |
| Next in National Rollout | Checklist driven by real registry coverage counts |

## Love • Grace • Mercy beacon framing (Anthony's)

- **Love** — food, health & care: agriculture, environment/water, health/human services, energy.
- **Grace** — referral, housing & community: grant portal/SPOC, housing, transportation,
  education, economic development, library/archives, broadband, open data.
- **Mercy** — crisis, emergency & protection: emergency management, governor/legislature.

## Honesty rules

- Listed/connected is never proof of facilities, coverage, or eligibility.
- Georgia reference beacons (Atlanta Community Food Bank, United Way 211,
  Georgia DBHDD Crisis & Access Line) were checked 2026-12-25 against
  acfb.org, 211.org, and dbhdd.georgia.gov. The reference image's DBHDD
  street address was outdated and was **not** copied; the verified
  200 Piedmont Ave SE address is shown instead.
- Eligibility examples always carry "verify in the NOFO".
- Missing data renders UNAVAILABLE. God First charter line; all welcome.

## All-states update (2026-12-25, Anthony correction)

The reference image was a design reference only — the platform is for
**all states in the repo**, not Georgia. Dashboard now lands on a
**National Overview** (totals, all-52 jurisdiction grid, federal beacons,
opportunities first, coverage matrix for every state). Every one of the
52 states/DC/PR gets the same complete dashboard view from real data:
geography counts (Census manifest: counties/places/subdivisions),
registry beacons with Love/Grace/Mercy + verification levels, grant
pathways & deadlines, project pipeline counts, crisis watch
(911/988/211 + state EMA/health beacons), coverage by category and
nationally, and a source-provenance audit trail with last-checked dates.

Deadlines: catalog deadlines for IN/KY/IL, Georgia's verified GEFA/DCA
deadlines shown only in Georgia's view as Georgia data, federal deadlines
for all; every state also gets **deadline pathways** — each registry
beacon with a refresh cadence and computed next-check date. Pathways are
doors to check, never invented deadline dates. When the Worker connector
routes (`/v1/usa/{state}/overview`) are live the dashboard notes the
connection; the static snapshot remains the honest fallback.

Verified programmatically 2026-12-25: 52/52 state shards have 14 entries
(12–14 registered beacons each), geography counts present for every
state, no placeholder/stub text, no bare "Verified", name exactly
"i-CARE GODFirst Edition", CSP intact, 375px layout.
