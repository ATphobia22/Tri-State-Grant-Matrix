# State Funding Depth — 2026-12-26

i-CARE GODFirst Edition. Anthony directive: finish state funding-program
depth for every state, county, township, and city — all 52 states/DC/PR,
no community left behind. Faith is our charter, never a gate on who is
served. Listed/human_verified describe source identity/category
evidence only — never proof of facilities, coverage, eligibility,
deadlines, or amounts. Missing = UNAVAILABLE, never invented.

## Baseline correction

An outdated pasted baseline (17/33/8/42 state-package counts) is
superseded. Correct baseline before this change: 52 state packages,
3,222 counties (schema v2, 28 fields), 32,333 places, 36,421
subdivisions, 2,112 registered sources / 1,661 human-verified beacons,
United States Grant Matrix 944 records (81 federal opportunities +
34 federal pathways + 728 state pathways + 101 curated programs).

## What landed

- **367 state funding programs** researched 2026-12-26 in six regional
  cohorts (south, west, northeast, plains, midwest, territories incl.
  AK/DC/HI/PR), 6–8 per jurisdiction: **294 human_verified, 73 listed**.
  Funding types: 204 discretionary grants, 68 formula grants,
  50 revolving loans, 40 mixed, 5 credit. SRF/revolving programs are
  labeled loans, never pure grants (one DE CWSRF grant set-aside is
  labeled as such from its evidence note). 28 carry a published future
  deadline; 339 are deadline UNAVAILABLE with the published cadence.
- Dataset: `site/data/state-funding/<XX>.json` ×52 + `index.json` +
  SHA-256 `manifest.json`; combined mirror
  `data/registry/state-funding.json`; committed research source
  `data/registry/state-funding-source.json`; schema
  `schemas/state-funding.schema.json`; builder
  `scripts/national/build_state_funding.py`. Each shard carries Census
  2024 geography completeness counts (counties/places/subdivisions)
  proving township/city coverage alongside funding depth.
- Grant Matrix: state shards gained `layer: "state_program"` records.
  Canonical-URL dedupe against matrix/catalog/source-ledger/beacon
  registry found **13 collisions** (below); existing records were kept
  and cross-referenced (`existing_refs`), and the 5 already in the
  matrix were not duplicated. Net new matrix records **+362**;
  matrix total **944 → 1,306**. Matrix builder
  (`scripts/national/build_us_grant_matrix.py`) regenerates the layer.
- Source ledger (`data/registry/source-ledger.json` + served copy):
  new `funding_programs` section (367 entries, canonical URLs,
  verification, collision cross-refs) + audit events
  `audit.2026-12-26.064/.065`. The ledger's `source_records` schema is
  for source doors, so programs live in their own section rather than
  inflating the source count.
- UI: dashboard state view lists the state's funding programs
  (funding-type loan-vs-grant label, deadline or UNAVAILABLE+cadence,
  eligible applicants, verification); catalog pathways include
  state-program records with the same labels; matrix UI gained a
  state-programs stat, category groups, and funding labels. Counts
  updated on dashboard/catalog/help/README (944 → 1,306).

## Collisions (kept existing, cross-referenced)

- IN `in-ocra-cdbg-planning-grants` — already: matrix:curated_program `IN-OCRA-PLAN`; catalog `IN-OCRA-PLAN`; catalog-docs `IN-OCRA-PLAN`
- IN `in-indiana-connectivity-program` — already: matrix:state_pathway `us-in-broadband`; matrix:curated_program `IN-IBO-ICP`; catalog `IN-IBO-ICP`; catalog-docs `IN-IBO-ICP`; beacon:IN `us-in-broadband`
- IN `in-idhs-flood-mitigation-assistance` — already: matrix:curated_program `IN-IDHS-SWIFT26`; catalog `IN-IDHS-SWIFT26`
- KY `ky-kyem-hazard-mitigation` — already: matrix:state_pathway `us-ky-emergency-management`; matrix:curated_program `KY-KYEM-HMA`; catalog `KY-KYEM-HMA`; catalog-docs `KY-KYEM-HMA`; beacon:KY `us-ky-emergency-management`
- CT `ct-bead` — already: matrix:state_pathway `us-ct-broadband`; beacon:CT `us-ct-broadband`
- NH `nh-cdbg` — already: ledger-source `state.NH.cdfa.funding-and-deadlines`
- MO `mo-community-development-block-grant` — already: beacon:MO `us-mo-housing-community-cdbg`
- KS `ks-community-development-block-grant` — already: beacon:KS `us-ks-housing-community-cdbg`
- NE `ne-community-development-block-grant` — already: beacon:NE `us-ne-housing-community-cdbg`
- SD `sd-community-development-block-grants` — already: beacon:SD `us-sd-housing-community-cdbg`
- ND `nd-community-development-block-grant` — already: beacon:ND `us-nd-housing-community-cdbg`
- FL `fl-small-cities-cdbg` — already: ledger-source `state.FL.commerce.cdbg-small-cities`; ledger-opp `opportunity.FL.FFY2026.small-cities-CDBG`
- GA `ga-cdbg` — already: ledger-source `state.GA.dca.cdbg`

## Per-state before/after

Matrix records = state shard records (pathways + curated + state
programs; federal records are shared). Geography = Census 2024
Gazetteer registry counts.

| State | Programs | Human-verified | Listed | Matrix before | Matrix after | Counties | Places | Subdivisions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AK | 8 | 8 | 0 | 14 | 22 | 30 | 355 | 37 |
| AL | 8 | 2 | 6 | 14 | 22 | 67 | 594 | 390 |
| AR | 8 | 2 | 6 | 14 | 22 | 75 | 625 | 1095 |
| AZ | 6 | 5 | 1 | 14 | 20 | 15 | 467 | 80 |
| CA | 7 | 7 | 0 | 14 | 21 | 58 | 1618 | 404 |
| CO | 6 | 1 | 5 | 14 | 20 | 64 | 482 | 209 |
| CT | 8 | 6 | 2 | 14 | 21 | 9 | 215 | 174 |
| DC | 8 | 8 | 0 | 14 | 22 | 1 | 1 | 1 |
| DE | 8 | 4 | 4 | 14 | 22 | 3 | 79 | 27 |
| FL | 7 | 7 | 0 | 14 | 21 | 67 | 956 | 316 |
| GA | 7 | 7 | 0 | 14 | 21 | 159 | 675 | 586 |
| HI | 8 | 8 | 0 | 14 | 22 | 5 | 163 | 44 |
| IA | 8 | 8 | 0 | 14 | 22 | 99 | 1026 | 1663 |
| ID | 6 | 6 | 0 | 14 | 20 | 44 | 236 | 170 |
| IL | 7 | 7 | 0 | 32 | 39 | 102 | 1461 | 1696 |
| IN | 8 | 8 | 0 | 36 | 41 | 92 | 976 | 1012 |
| KS | 7 | 7 | 0 | 14 | 21 | 105 | 740 | 1525 |
| KY | 7 | 7 | 0 | 35 | 41 | 120 | 555 | 493 |
| LA | 8 | 2 | 6 | 14 | 22 | 64 | 489 | 576 |
| MA | 7 | 6 | 1 | 14 | 21 | 14 | 248 | 357 |
| MD | 7 | 5 | 2 | 14 | 21 | 24 | 536 | 290 |
| ME | 7 | 3 | 4 | 14 | 21 | 16 | 155 | 529 |
| MI | 7 | 7 | 0 | 14 | 21 | 83 | 745 | 1580 |
| MN | 7 | 7 | 0 | 14 | 21 | 87 | 915 | 2759 |
| MO | 7 | 7 | 0 | 14 | 21 | 115 | 1082 | 1394 |
| MS | 8 | 2 | 6 | 14 | 22 | 82 | 427 | 410 |
| MT | 6 | 6 | 0 | 14 | 20 | 56 | 497 | 194 |
| NC | 7 | 4 | 3 | 14 | 21 | 100 | 776 | 1041 |
| ND | 7 | 7 | 0 | 14 | 21 | 53 | 406 | 1761 |
| NE | 7 | 7 | 0 | 14 | 21 | 93 | 593 | 1182 |
| NH | 7 | 6 | 1 | 14 | 21 | 10 | 100 | 260 |
| NJ | 7 | 1 | 6 | 14 | 21 | 21 | 700 | 569 |
| NM | 6 | 6 | 0 | 14 | 20 | 33 | 528 | 130 |
| NV | 7 | 6 | 1 | 14 | 21 | 17 | 132 | 71 |
| NY | 7 | 7 | 0 | 14 | 21 | 62 | 1293 | 1023 |
| OH | 7 | 7 | 0 | 14 | 21 | 88 | 1265 | 1607 |
| OK | 7 | 7 | 0 | 14 | 21 | 77 | 846 | 305 |
| OR | 6 | 6 | 0 | 14 | 20 | 36 | 426 | 212 |
| PA | 7 | 4 | 3 | 14 | 21 | 67 | 2002 | 2573 |
| PR | 8 | 5 | 3 | 14 | 22 | 78 | 292 | 939 |
| RI | 7 | 5 | 2 | 14 | 21 | 5 | 36 | 40 |
| SC | 7 | 7 | 0 | 14 | 21 | 46 | 475 | 299 |
| SD | 7 | 7 | 0 | 14 | 21 | 66 | 485 | 1328 |
| TN | 7 | 2 | 5 | 14 | 21 | 95 | 504 | 844 |
| TX | 7 | 7 | 0 | 14 | 21 | 254 | 1863 | 862 |
| UT | 6 | 6 | 0 | 14 | 20 | 29 | 334 | 93 |
| VA | 7 | 7 | 0 | 14 | 21 | 133 | 688 | 552 |
| VT | 7 | 7 | 0 | 14 | 21 | 14 | 180 | 256 |
| WA | 6 | 6 | 0 | 14 | 20 | 39 | 639 | 242 |
| WI | 7 | 7 | 0 | 14 | 21 | 72 | 808 | 1925 |
| WV | 7 | 2 | 5 | 14 | 21 | 55 | 439 | 225 |
| WY | 6 | 5 | 1 | 14 | 20 | 23 | 205 | 71 |
| **Total** | **367** | **294** | **73** | — | **1,306 matrix total** | **3,222** | **32,333** | **36,421** |

## Method

Official state program pages opened where possible (human_verified);
pages that rate-limited (HTTP 429), rendered placeholders, or were
only reachable via official search snippets are recorded as `listed`
and never upgraded without a page open. Eligibility, deadlines, and
amounts are copied only where the official page published them;
otherwise UNAVAILABLE. A source catalog or successful page open is
never treated as proof of eligibility or coverage (Anthony's standing
rule, 2026-12-25). Branch rule applied practically: shared platform
work on main in regional/logical batches, not 52 state branches.

## Gaps / honest limits

- **73 listed** entries await a successful official-page open to reach
  human_verified — concentrated in south (32) and northeast (30)
  cohorts after 429/rate-limit responses; AL/AR/LA/MS/NJ have 6 each.
  Re-open pass is the next depth step; do not upgrade on snippets.
- **Health is thin in west (2) and northeast (0)** of 26 health
  programs nationally; rural-health transformation programs were
  captured where states published them, but a dedicated health pass
  for those cohorts is still owed.
- **Stale-cycle pages flagged**: several evidence notes record prior
  cycles (e.g. AZ CDBG FFY2023-24 NOFA, OR wildfire May 2024 manual,
  CT/NJ/PA/VA cycles already closed at research time). Those records
  carry deadline UNAVAILABLE + cadence and the stale cycle is named in
  `evidence_note`; amounts from stale cycles must be re-verified in
  the current NOFO before use.
- 155 programs have eligible applicants UNAVAILABLE and 184 have no
  published amount in the opened page; both stay UNAVAILABLE.
- 9 official URLs are `http://` as researched (official pages/PDFs);
  kept verbatim rather than guessing an https equivalent.
- Worker API does not yet serve state-funding records; the dataset is
  static on Pages and in the matrix shards. `/readyz` and
  `/api/usa/states` are unchanged.
