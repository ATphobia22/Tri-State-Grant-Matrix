# State Packages — corrected baseline and completion (2026-12-25)

## Corrected baseline (Anthony audit, verified file-by-file)
Anthony's audit was directionally right and is corrected on counts by tree evidence:
source repo `ATphobia22/I-CARE-GODFirst` main held 20 state directories at
`data/states/<USPS>/{README.md,counties.json,sources.json,state.json}`, each with all four files.
**11 complete:** DE HI IA IL IN KY MI MN OH RI WI. **9 partial/stub** (not 3):
AK AZ CT MA ME NH NV VT WY. **30 states + DC + PR missing** (not 36 states):
AL AR CA CO FL GA ID KS LA MD MO MS MT NC ND NE NJ NM NY OK OR PA SC SD TN TX UT VA WA WV + DC PR.
The research ledger (`data/registry/source-ledger.json`, 50-state matrix) is a research
ledger — **ledger rows are not published packages**. Any save-state completion claim
contradicting these counts is superseded by this document; outdated commit references
must not be republished (exact save-state body was UNAVAILABLE under GitHub 429 at audit time).

## Completion
All **52 jurisdictions (50 states + DC + PR)** now have complete four-file packages in
`data/states/<USPS>/`, published for the dashboard at `site/data/state-packages/<USPS>/`
with `index.json` + SHA-256 `manifest.json`. Dashboard state view routes `#XX` to its package.
No state branches existed in the target repo (14 branches, none state); packages land on
main in batches per Anthony's rule, state branch only for future state-specific updates merged back.

Listed/connected/human_verified describe source identity/category evidence only — never proof of facilities, coverage, program eligibility, deadlines, or amounts. Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.

| Code | Name | Status | Counties | Sources | Verification counts |
|---|---|---|---:|---:|---|
| AK | Alaska | complete | 30 | 24 | {'connected': 1, 'listed': 10, 'human_verified': 13} |
| AL | Alabama | complete | 67 | 19 | {'human_verified': 14, 'listed': 5} |
| AR | Arkansas | complete | 75 | 20 | {'human_verified': 13, 'listed': 7} |
| AZ | Arizona | complete | 15 | 25 | {'connected': 1, 'listed': 12, 'human_verified': 12} |
| CA | California | complete | 58 | 25 | {'connected': 1, 'human_verified': 16, 'listed': 8} |
| CO | Colorado | complete | 64 | 21 | {'unavailable': 1, 'human_verified': 12, 'listed': 7, 'connected': 1} |
| CT | Connecticut | complete | 9 | 18 | {'human_verified': 15, 'listed': 3} |
| DC | District of Columbia | complete | 1 | 17 | {'human_verified': 13, 'connected': 1, 'listed': 3} |
| DE | Delaware | complete | 3 | 17 | {'human_verified': 5, 'listed': 10, 'connected': 2} |
| FL | Florida | complete | 67 | 18 | {'connected': 2, 'human_verified': 9, 'listed': 7} |
| GA | Georgia | complete | 159 | 18 | {'connected': 1, 'human_verified': 12, 'listed': 5} |
| HI | Hawaii | complete | 5 | 19 | {'unavailable': 2, 'human_verified': 9, 'connected': 3, 'listed': 5} |
| IA | Iowa | complete | 99 | 17 | {'human_verified': 14, 'listed': 3} |
| ID | Idaho | complete | 44 | 24 | {'connected': 1, 'human_verified': 14, 'listed': 9} |
| IL | Illinois | complete | 102 | 18 | {'unavailable': 1, 'listed': 14, 'connected': 3} |
| IN | Indiana | complete | 92 | 19 | {'unavailable': 1, 'human_verified': 13, 'listed': 5} |
| KS | Kansas | complete | 105 | 20 | {'unavailable': 1, 'human_verified': 13, 'connected': 1, 'listed': 5} |
| KY | Kentucky | complete | 120 | 19 | {'human_verified': 11, 'listed': 7, 'connected': 1} |
| LA | Louisiana | complete | 64 | 18 | {'connected': 2, 'human_verified': 13, 'listed': 3} |
| MA | Massachusetts | complete | 14 | 18 | {'human_verified': 14, 'listed': 4} |
| MD | Maryland | complete | 24 | 18 | {'human_verified': 14, 'listed': 4} |
| ME | Maine | complete | 16 | 18 | {'human_verified': 14, 'listed': 4} |
| MI | Michigan | complete | 83 | 18 | {'unavailable': 1, 'human_verified': 4, 'listed': 12, 'connected': 1} |
| MN | Minnesota | complete | 87 | 18 | {'unavailable': 1, 'human_verified': 12, 'listed': 5} |
| MO | Missouri | complete | 115 | 21 | {'human_verified': 16, 'listed': 5} |
| MS | Mississippi | complete | 82 | 18 | {'connected': 3, 'human_verified': 10, 'listed': 5} |
| MT | Montana | complete | 56 | 20 | {'unavailable': 2, 'listed': 11, 'human_verified': 7} |
| NC | North Carolina | complete | 100 | 20 | {'human_verified': 14, 'connected': 1, 'listed': 5} |
| ND | North Dakota | complete | 53 | 21 | {'unavailable': 2, 'human_verified': 15, 'listed': 4} |
| NE | Nebraska | complete | 93 | 20 | {'unavailable': 2, 'human_verified': 14, 'listed': 4} |
| NH | New Hampshire | complete | 10 | 19 | {'human_verified': 12, 'listed': 6, 'unavailable': 1} |
| NJ | New Jersey | complete | 21 | 18 | {'human_verified': 13, 'connected': 1, 'listed': 4} |
| NM | New Mexico | complete | 33 | 19 | {'connected': 1, 'human_verified': 12, 'listed': 6} |
| NV | Nevada | complete | 17 | 25 | {'connected': 1, 'listed': 10, 'human_verified': 14} |
| NY | New York | complete | 62 | 18 | {'human_verified': 14, 'listed': 4} |
| OH | Ohio | complete | 88 | 19 | {'unavailable': 1, 'human_verified': 13, 'listed': 5} |
| OK | Oklahoma | complete | 77 | 19 | {'listed': 12, 'connected': 1, 'human_verified': 6} |
| OR | Oregon | complete | 36 | 24 | {'connected': 5, 'human_verified': 12, 'listed': 7} |
| PA | Pennsylvania | complete | 67 | 19 | {'human_verified': 14, 'listed': 5} |
| PR | Puerto Rico | complete | 78 | 18 | {'human_verified': 13, 'connected': 1, 'listed': 4} |
| RI | Rhode Island | complete | 5 | 18 | {'human_verified': 11, 'connected': 3, 'listed': 4} |
| SC | South Carolina | complete | 46 | 18 | {'connected': 1, 'human_verified': 13, 'listed': 4} |
| SD | South Dakota | complete | 66 | 21 | {'unavailable': 4, 'connected': 1, 'human_verified': 13, 'listed': 3} |
| TN | Tennessee | complete | 95 | 18 | {'connected': 3, 'human_verified': 11, 'listed': 4} |
| TX | Texas | complete | 254 | 20 | {'unavailable': 1, 'human_verified': 15, 'listed': 4} |
| UT | Utah | complete | 29 | 20 | {'human_verified': 13, 'listed': 6, 'connected': 1} |
| VA | Virginia | complete | 133 | 19 | {'human_verified': 16, 'listed': 3} |
| VT | Vermont | complete | 14 | 18 | {'connected': 1, 'human_verified': 13, 'listed': 4} |
| WA | Washington | complete | 39 | 24 | {'connected': 1, 'human_verified': 16, 'listed': 7} |
| WI | Wisconsin | complete | 72 | 17 | {'unavailable': 1, 'human_verified': 13, 'listed': 3} |
| WV | West Virginia | complete | 55 | 20 | {'human_verified': 14, 'listed': 5, 'unavailable': 1} |
| WY | Wyoming | complete | 23 | 20 | {'unavailable': 4, 'human_verified': 13, 'listed': 3} |

## Completion pass 2026-12-25 (multi-agent, multi-route)
All 331 listed/unavailable package sources re-checked by six regional agents opening official pages; six more discovery agents searched every state via different routes (official .gov directories, USA.gov/federal directories, association finders — Feeding America, LSC, ACL, SBDC, Community Action — foundation/United Way locators, university extension, Spanish-first for PR, tribal official resources). 237 new deduped sources added (211, food bank, legal aid, aging/ADRC, disability, veterans, SBDC, childcare, community action, housing counseling, VOAD, rural health).
Totals: 1,017 -> 1,254 sources; human_verified 639 -> 946; connected 47 -> 65; listed 304 -> 225 (remaining mostly browser rate-limit/bot-blocked opens, evidence noted per entry); unavailable 27 -> 18 (mostly EO 12372 SPOC non-participant states with no SPOC, plus WY/NH/WV open-data and HI SPOC — no official source exists, none invented).
Verification = source identity/category only, never facilities/coverage/eligibility/deadlines.

## Census county-package expansion (2026-12-26)
Anthony's focus on the remaining 42 states was treated as a depth audit of the
published packages, because all 52 four-file packages already existed. County
counts were already complete (3,222), but field depth was uneven: 1,072 rows
carried the full Gazetteer field set, 868 lacked land/water area, 1,043 were
partial, and 239 carried only GEOID/FIPS/name. All 52 jurisdictions — the
remaining 42 plus the 10 deepest, DC and PR included — were expanded to one
canonical standard, `icare.state_package.counties.v2`, generated by
`scripts/national/expand_county_packages.py` from the in-repo Census 2024
Gazetteer registry. Every one of the 3,222 counties/county-equivalents now
carries id, GEOID, county/state FIPS, parent/state/county GEOID, USPS, name,
type, derived jurisdiction_type (county, parish, borough, census area,
municipality, planning region, independent city, municipio, district),
ANSI code, land/water area (sq mi), center lat/lon, provenance, review state,
source and as_of. County seat is not a Gazetteer field and is explicitly
UNAVAILABLE, never guessed. Both mirrors (`data/states/<XX>/counties.json`,
`site/data/state-packages/<XX>/counties.json`) are byte-identical; index
source/verification counts were preserved and manifest county hashes updated.
