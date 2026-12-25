# National jurisdiction registry

Geography/routing foundation for scaling the Tri-State Grant Matrix
beyond its original 9 counties: a sharded, lazily loaded registry of
U.S. Census geographic units — states and state equivalents, counties
and county equivalents, places, and county subdivisions — keyed by
GEOID with a state > county > unit hierarchy.

> **Registry = geography/routing only. A jurisdiction-type match is
> not an eligibility determination.** That a unit is a county and a
> program accepts county applicants does not make that county eligible
> for that program. Eligibility is decided by each program's own
> rules (geography limits, population, match, deadlines) and human
> review. Every generated shard carries this disclaimer.

## How to run

Standard library only; Python 3.10+.

```bash
# Full national build — downloads the Census Gazetteer files and
# writes states.json plus one shard set per state:
python3 scripts/national/build_national_registry.py

# States index only (small; no per-state shards):
python3 scripts/national/build_national_registry.py --states-only

# Offline / fixture mode — read Gazetteer .txt or .zip files from a
# local directory instead of downloading:
python3 scripts/national/build_national_registry.py \
    --fixture-dir scripts/national/fixtures

# Explicit output directory and provenance date:
python3 scripts/national/build_national_registry.py \
    --out-dir site/data/national --as-of 2026-12-25
```

Tests (offline, synthetic fixture — state FIPS 99/98, "Example
State"; never publish fixture output as registry data):

```bash
python3 scripts/national/test_build_national_registry.py
```

## Output layout (lazy per-state loading)

```
site/data/national/
  states.json                 # index — load first, always small
  <state-fips>/counties.json      # load on demand
  <state-fips>/places.json        # load on demand
  <state-fips>/subdivisions.json  # load on demand
```

The client fetches `states.json` once, then fetches only the selected
state's shard(s). Each state record carries its relative shard paths
(`shards.counties` etc.), so the client never hard-codes the layout.
No shard contains another state's records, so national scale never
means a national-sized download.

Each shard is a self-describing envelope: `schema_version`
(`v3-national`), `kind`, `status`, `state_geoid`, `as_of`, `source`
(name, exact URL, vintage, provenance), `count`, `disclaimer`, and
`records` sorted by GEOID.

## Data sources

U.S. Census Bureau Gazetteer files, 2024 vintage (national files,
tab-delimited text inside zip archives). URLs are configurable
constants at the top of `build_national_registry.py`
(`GAZETTEER_YEAR`, `BASE_URL`, `GAZETTEER_FILES`):

| Kind | File |
| --- | --- |
| States | `https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_state_national.zip` |
| Counties | `https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip` |
| Places | `https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_place_national.zip` |
| County subdivisions | `https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_cousubs_national.zip` |

Coverage honesty: the 2024 Gazetteer covers the 50 states, the
District of Columbia, and Puerto Rico. The Island Areas (American
Samoa, Guam, Northern Mariana Islands, U.S. Virgin Islands) are **not**
in these files and therefore not in the registry. That is a source
limitation, not a claim those jurisdictions don't exist; adding them
needs a separate authoritative source and review.

GEOID hierarchy: state = 2 digits; county = state + 3; county
subdivision = county + 5; place = state + 5. **A place GEOID embeds
only the state, not a county**, and the Gazetteer does not assign
places to counties (places can span county lines). Place records
therefore have `parent_geoid` = state, `county_geoid: null`, and
`county_assignment: "UNAVAILABLE"`. A place-to-county crosswalk is
future work requiring its own source and review — it must never be
guessed from the GEOID or the place name.

## Provenance and UNAVAILABLE labeling

- Fields copied from the Gazetteer: `provenance: "OBSERVED"`, with
  the exact source URL and `as_of` date on every shard.
- Parent/state/county codes parsed out of the GEOID: DERIVED (stated
  in each shard's `source.derived_fields`).
- Anything the source does not provide is `null` / `"UNAVAILABLE"` —
  never zero, never invented. SCENARIO is never used for registry
  geography.
- If the Census source is unreachable, do **not** fabricate a
  registry. Write `states.json` with `status: "UNAVAILABLE"`, an empty
  `records` list, and the exact generation command, and say so in the
  change description. The build script fails loudly (non-zero exit)
  on download or fixture errors rather than emitting a partial
  registry dressed as complete; it also refuses to write if a unit
  references a state GEOID absent from the state file.
- Generated shards are never hand-edited. Fix the builder or the
  source, re-run, and review the diff.

## Refresh cadence

- Re-run when Census publishes a new Gazetteer vintage (annually;
  the 2024 state file was posted 2025-01-23). Bump `GAZETTEER_YEAR`,
  re-run the full build, run the tests, and review the shard diff
  for boundary/name changes before committing — entity names and
  codes are not guaranteed stable across vintages.
- Between vintages, the registry does not change; there is no live
  polling. `as_of` records when the shard was generated from the
  named vintage, not a claim of real-time accuracy.
- Official websites and grant-routing contacts are **not** in the
  Gazetteer and are not generated here. They belong in the reviewed
  jurisdiction records (see `schemas/jurisdiction.schema.json`),
  added per jurisdiction with their own source and review state —
  starting from the existing 120 jurisdictions, never bulk-invented
  for the nation.
