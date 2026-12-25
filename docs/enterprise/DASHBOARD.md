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
