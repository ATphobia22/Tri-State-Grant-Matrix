# Jurisdiction breakdown — county → city/town/village/township

A grant can be open to one type of local government and closed to
another, so the nine counties are broken into their actual units:
**120 jurisdictions** — 9 county governments, 16 cities, 19 Indiana
towns, 18 Illinois villages, 58 townships.

**Standing rule: a jurisdiction-type match is a search filter, never an
eligibility determination.** Every surface that uses this data carries
the label: *"Programs that accept this type of applicant. A type match
is not eligibility — verify eligibility in the NOFO."* Population
thresholds, entitlement status, match, capacity, and open-grant limits
decide real eligibility.

## The units, by state

- **Indiana** — counties, cities, incorporated towns, civil townships.
  Townships are real applicants for some programs (USDA Community
  Facilities, FEMA subapplicant routes) and excluded from others
  (Indiana OCRA CDBG: counties, cities and incorporated towns only;
  unincorporated areas apply through the county).
- **Illinois** — counties, cities, villages, civil townships. Illinois
  CDBG names townships as eligible, but a township application must not
  include incorporated areas. **Wabash County never adopted township
  government** — its 8 precincts are recorded as a note, not as units.
- **Kentucky** — counties (fiscal court) and incorporated cities only.
  Kentucky has **no civil townships**. Census county subdivisions are
  statistical CCDs and magisterial districts are election districts;
  neither can apply for a grant. Unincorporated-area projects go
  through the county. The data says this explicitly:
  `"townships": []` plus a note — the absence is data, not a gap.

Multi-county places are flagged (`multi_county: true` + note):
Grayville (Edwards + White), Mill Shoals (Wayne + White), New Haven
(Gallatin + White, listed under both counties). CDPs are excluded —
they are not incorporated governments. Population is `null` throughout
(no cited figure loaded; never invented) and GEOID is present only
where seen in a source.

## Files

| Path | Role |
|---|---|
| `site/data/jurisdictions.json` | Authority. Schema `tristate.grants.jurisdictions.v1`; per-unit `id`, `name`, `type`, `county`, `county_fips`, `state`, `geoid`, `population`, `multi_county`, `note`, `sources[]`, `as_of`. |
| `site/jurisdictions.js` | Picker logic (pure helpers + DOM wiring). Static-first: works from `jurisdictions.json` + `catalog.json` alone if the Worker is down. |
| `site/index.html` | Picker panel (county → "I am / I live in" grouped unit list), applicant-type chips on cards, honest summary line. Mobile-first, 375px, 48px tap targets. |
| `cloudflare/src/handler.mjs` | `GET /v1/jurisdictions`, `jurisdiction_type` filter on `GET /v1/programs`, jurisdiction count on `/readyz` (source v2.2.0). |
| `scripts/applicant-types-reviewed.json` | Human-reviewed applicant-type assignments. The only source of `applicant_types` values. |
| `scripts/backfill-applicant-types.mjs` | Applies the reviewed assignments to `site/data/catalog.json`; everything else gets `applicant_types: null`. |

## Catalog schema addition

Each program record gains:

```json
"applicant_types": ["city", "town", "county"],
"applicant_notes": "IN OCRA: unincorporated areas apply through county. Verify in NOFO.",
"applicant_types_reviewed": "2026-12-17"
```

Controlled vocabulary: `county, city, town, village, township,
special_district, nonprofit, tribal, state_agency, individual,
business`. Town and village stay distinct (different legal units);
the UI groups them only for display.

**Unreviewed is a first-class state.** A program with
`"applicant_types": null` has not been checked yet. The picker shows
it under "not yet reviewed" (never hidden, never guessed), the card
chip says so, and the API counts it in
`applicant_types_unreviewed_in_scope`. Backfill order is
deadline-bearing programs first; `tests/test_jurisdictions.py` fails
if a deadline-bearing program is neither reviewed nor named with a
reason in `deadline_bearing_not_yet_reviewed`.

To review more programs: check the current NOFO/program guidelines,
add the assignment (types + note + review date) to
`scripts/applicant-types-reviewed.json`, run
`node scripts/backfill-applicant-types.mjs --write`, re-seed D1
(`npm run d1:seed` in `cloudflare/`, or the normal deploy), and run
the tests. Never infer types from a program's name, sector, or scope.

## API

```
GET /v1/jurisdictions
  -> { total: 120, counties: [...], eligibility_verified: false,
       jurisdiction_match_is_eligibility_decision: false, note, ... }

GET /v1/jurisdictions?county=21101
  -> { county: {..., townships: [], note: "Kentucky has no civil townships..."},
       county_government: [...], cities: [3], towns: [], villages: [],
       townships: [], total: 4, ...honesty fields }

GET /v1/jurisdictions?county=18129&type=township
  -> 10 townships; other groups empty. Unknown county 404, bad type 400.

GET /v1/programs?jurisdiction_type=township&county=18129
  -> programs whose reviewed applicant_types include "township" AND
     whose scope covers the county (federal or that state), plus
     applicant_types_unreviewed_in_scope and the honesty fields.
     jurisdiction_type accepts the full applicant vocabulary (so
     special_district / nonprofit fire and utility applicants work).
```

Jurisdictions are served from the bundled JSON import, not D1: the
JSON is the authority and no join is needed. Programs stay D1-backed,
so a catalog applicant-types change needs the normal D1 re-seed before
the API filter reflects it (the static site reflects it immediately).

## Worked examples (why the breakdown matters)

- **Point Township, Posey County, IN** — USDA Community Facilities and
  FEMA subapplicant routes may accept the township; an OCRA CDBG
  project for the unincorporated area must be led by Posey County or
  an incorporated town.
- **City of Henderson, KY** — a HUD entitlement community, excluded
  from Kentucky state CDBG. Corydon, Robards, and Henderson County
  are not. A county-only filter gives Henderson city users a false
  lead and hides Corydon/Robards' real one.
- **Gray Township vs Grayville, White County, IL** — both can apply
  to Illinois CDBG, but the township application cannot include the
  incorporated Grayville area.
- **Evansville, IN** — over USDA rural caps and entitlement-scale;
  Darmstadt (town, same county) and Vanderburgh townships sit under
  thresholds Evansville cannot use.
- **Unincorporated Kentucky** — no township exists to pick; the picker
  routes to the county fiscal court and says so plainly.

## Not yet done (honest list)

- GEOID coverage is partial by design; complete it from Census
  Gazetteer files before any boundary work.
- Populations are not loaded; add only cited Census figures when
  threshold badges are built.
- Special districts (fire, water, sewer, library, school) are a
  note-level applicant hint, not inventoried units.
- No township-boundary map in v1 of this feature.
- Most catalog programs are still `applicant_types: null`; the
  deadline-bearing set is classified first (reviewed or named with a
  reason), the rest follow by sector with review dates.
