#!/usr/bin/env python3
"""Build the national jurisdiction registry for the Tri-State Grant Matrix.

WHAT THIS IS
------------
A geography / routing registry only. It lists Census geographic units
(states and state equivalents, counties and county equivalents, places,
and county subdivisions) with their GEOIDs and parent hierarchy so the
site can route a user to the right jurisdiction shard and, from there,
to grant programs whose *applicant type* may match.

WHAT THIS IS NOT
----------------
It is not an eligibility determination. A jurisdiction-type match
(e.g. "this is a county" and a program accepts "county" applicants)
does NOT mean that jurisdiction is eligible for that program.
Eligibility depends on the program's own rules, geography limits,
population thresholds, match requirements, deadlines, and review.
Every shard this script writes carries that disclaimer verbatim.

DATA SOURCE
-----------
U.S. Census Bureau Gazetteer files (national, tab-delimited text inside
zip archives). The Gazetteer provides geographic identifier codes,
names, area measurements, and representative latitude/longitude for
selected geographic area types. The 2024 files cover the 50 states,
the District of Columbia, and Puerto Rico; the Island Areas
(American Samoa, Guam, Northern Mariana Islands, U.S. Virgin Islands)
are NOT included in these files, so they do not appear in the
registry. That absence is a source limitation, recorded here and in
the README -- it is not a claim that those jurisdictions do not exist.

URLs are configurable constants below (GAZETTEER_YEAR / BASE_URL /
GAZETTEER_FILES). To move to a newer vintage, change GAZETTEER_YEAR
(and the file-name templates if Census renames them), re-run, and
review the diff before committing. Never hand-edit generated shards.

OUTPUT LAYOUT (sharded for lazy per-state loading)
--------------------------------------------------
    <out-dir>/states.json                  -- small index, load first
    <out-dir>/<state-fips>/counties.json   -- load on demand
    <out-dir>/<state-fips>/places.json     -- load on demand
    <out-dir>/<state-fips>/subdivisions.json

The front end should fetch states.json once, then fetch only the
selected state's shard(s). Each state record in states.json carries
the relative shard paths so the client never hard-codes the layout.
No shard contains another state's records.

GEOID HIERARCHY (state > county > unit)
---------------------------------------
GEOIDs are concatenated FIPS codes:
  * state / state equivalent : 2 digits            (e.g. "18")
  * county / equivalent      : state + 3 digits    (e.g. "18129")
  * county subdivision       : county + 5 digits   (e.g. "1812900000")
  * place                    : state + 5 digits    (e.g. "1800000")

IMPORTANT: a place GEOID embeds only the state, NOT a county, and the
Gazetteer place file does not assign places to counties (many places
span county lines). This script therefore sets a place's parent to its
state and marks county_geoid as null with
county_assignment="UNAVAILABLE" rather than inventing a county.
County assignment for places requires a separate authoritative
crosswalk and human review; until then it stays UNAVAILABLE.

PROVENANCE / HONEST LABELS
--------------------------
Records copied from the Gazetteer are labeled provenance="OBSERVED"
with the exact source URL and an as_of date on every shard. Values
this script derives by parsing the GEOID (parent codes) are labeled
in the shard envelope as DERIVED. Anything the source does not
provide is null / "UNAVAILABLE" -- never zero, never guessed.

USAGE
-----
    # Full national build (downloads from Census):
    python3 scripts/national/build_national_registry.py

    # States index only (no per-state shards):
    python3 scripts/national/build_national_registry.py --states-only

    # Offline build from a local fixture / mirror directory:
    python3 scripts/national/build_national_registry.py \
        --fixture-dir scripts/national/fixtures

    # Explicit output directory and as-of date:
    python3 scripts/national/build_national_registry.py \
        --out-dir site/data/national --as-of 2026-12-25

Standard library only. No third-party dependencies.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import urllib.request
import zipfile
from datetime import date
from pathlib import Path

# --------------------------------------------------------------------------
# Configurable source constants. Documented in scripts/national/README.md.
# --------------------------------------------------------------------------

SCHEMA_VERSION = "v3-national"

GAZETTEER_YEAR = 2024
BASE_URL = (
    "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/"
    f"{GAZETTEER_YEAR}_Gazetteer"
)

# kind -> national zip file name under BASE_URL.
# Census naming (2024 vintage, verified against the directory listing):
#   2024_Gaz_state_national.zip, 2024_Gaz_counties_national.zip,
#   2024_Gaz_place_national.zip, 2024_Gaz_cousubs_national.zip
GAZETTEER_FILES = {
    "states": f"{GAZETTEER_YEAR}_Gaz_state_national.zip",
    "counties": f"{GAZETTEER_YEAR}_Gaz_counties_national.zip",
    "places": f"{GAZETTEER_YEAR}_Gaz_place_national.zip",
    "subdivisions": f"{GAZETTEER_YEAR}_Gaz_cousubs_national.zip",
}

SOURCE_NAME = f"U.S. Census Bureau {GAZETTEER_YEAR} Gazetteer Files"

DISCLAIMER = (
    "Geography/routing registry only. A jurisdiction-type match is not "
    "an eligibility determination; program eligibility depends on each "
    "program's own rules and review."
)

# Fixture / offline file names accepted per kind, in preference order.
# A fixture directory may contain the real Census zip names, the
# extracted .txt names, or the short names used by the test fixtures.
FIXTURE_CANDIDATES = {
    "states": [
        GAZETTEER_FILES["states"],
        f"{GAZETTEER_YEAR}_Gaz_state_national.txt",
        "states.txt",
        "state.txt",
    ],
    "counties": [
        GAZETTEER_FILES["counties"],
        f"{GAZETTEER_YEAR}_Gaz_counties_national.txt",
        "counties.txt",
        "county.txt",
    ],
    "places": [
        GAZETTEER_FILES["places"],
        f"{GAZETTEER_YEAR}_Gaz_place_national.txt",
        "places.txt",
        "place.txt",
    ],
    "subdivisions": [
        GAZETTEER_FILES["subdivisions"],
        f"{GAZETTEER_YEAR}_Gaz_cousubs_national.txt",
        "subdivisions.txt",
        "cousubs.txt",
    ],
}

# State-equivalent classification by FIPS. The Gazetteer lists DC and
# Puerto Rico alongside the 50 states; label them for what they are
# instead of calling everything a "state".
STATE_EQUIVALENT_TYPES = {
    "11": "district",   # District of Columbia
    "72": "territory",  # Puerto Rico
}


def source_url(kind: str) -> str:
    """Exact download URL for one Gazetteer kind."""
    return f"{BASE_URL}/{GAZETTEER_FILES[kind]}"


# --------------------------------------------------------------------------
# Input: download or fixture, zip or plain text, tab-delimited rows.
# --------------------------------------------------------------------------

def _rows_from_text(text: str) -> list[dict[str, str]]:
    """Parse tab-delimited Gazetteer text into stripped dict rows."""
    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    if reader.fieldnames is None:
        raise ValueError("Gazetteer text has no header row")
    # Census pads fields with trailing spaces; strip keys and values.
    rows = []
    for raw in reader:
        row = {
            (key or "").strip(): (value or "").strip()
            for key, value in raw.items()
            if key is not None
        }
        if any(row.values()):
            rows.append(row)
    return rows


def _rows_from_bytes(data: bytes, origin: str) -> list[dict[str, str]]:
    """Parse bytes that are either a zip containing one .txt or raw text."""
    if data[:2] == b"PK":  # zip archive
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            names = [n for n in archive.namelist() if n.lower().endswith(".txt")]
            if not names:
                raise ValueError(f"{origin}: zip contains no .txt member")
            text = archive.read(names[0]).decode("utf-8", errors="replace")
    else:
        text = data.decode("utf-8", errors="replace")
    return _rows_from_text(text)


def load_rows(kind: str, fixture_dir: Path | None) -> list[dict[str, str]]:
    """Load Gazetteer rows for *kind* from a fixture dir or the network.

    Raises FileNotFoundError for a missing fixture file and lets network
    errors propagate: a failed build must fail loudly, never emit a
    partial registry dressed up as complete.
    """
    if fixture_dir is not None:
        for name in FIXTURE_CANDIDATES[kind]:
            candidate = fixture_dir / name
            if candidate.is_file():
                return _rows_from_bytes(candidate.read_bytes(), str(candidate))
        raise FileNotFoundError(
            f"fixture file for '{kind}' not found in {fixture_dir} "
            f"(looked for: {', '.join(FIXTURE_CANDIDATES[kind])})"
        )
    url = source_url(kind)
    request = urllib.request.Request(
        url, headers={"User-Agent": "tri-state-grant-matrix/national-registry"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        return _rows_from_bytes(response.read(), url)


# --------------------------------------------------------------------------
# Record builders. One per kind; each returns plain JSON-ready dicts.
# --------------------------------------------------------------------------

def _float_or_none(value: str | None) -> float | None:
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


def _common(row: dict[str, str]) -> dict:
    return {
        "name": row.get("NAME") or None,
        "usps": row.get("USPS") or None,
        "ansi_code": row.get("ANSICODE") or None,
        "land_area_sqmi": _float_or_none(row.get("ALAND_SQMI")),
        "water_area_sqmi": _float_or_none(row.get("AWATER_SQMI")),
        "lat": _float_or_none(row.get("INTPTLAT")),
        "lon": _float_or_none(row.get("INTPTLONG")),
        "provenance": "OBSERVED",
        "review_state": "unreviewed",
    }


def build_state_records(rows: list[dict[str, str]]) -> list[dict]:
    records = []
    for row in rows:
        geoid = (row.get("GEOID") or "").zfill(2)
        record = {
            "id": f"state:{geoid}",
            "geoid": geoid,
            "fips": geoid,
            "type": STATE_EQUIVALENT_TYPES.get(geoid, "state"),
            "parent_geoid": None,
            # Relative shard paths for lazy per-state loading. The
            # client resolves these against the states.json URL.
            "shards": {
                "counties": f"{geoid}/counties.json",
                "places": f"{geoid}/places.json",
                "subdivisions": f"{geoid}/subdivisions.json",
            },
        }
        record.update(_common(row))
        records.append(record)
    return sorted(records, key=lambda r: r["geoid"])


def build_county_records(rows: list[dict[str, str]]) -> list[dict]:
    records = []
    for row in rows:
        geoid = (row.get("GEOID") or "").zfill(5)
        record = {
            "id": f"county:{geoid}",
            "geoid": geoid,
            "fips": geoid[2:],
            "type": "county_equivalent",
            "state_geoid": geoid[:2],
            "county_geoid": geoid,
            "parent_geoid": geoid[:2],
        }
        record.update(_common(row))
        records.append(record)
    return sorted(records, key=lambda r: r["geoid"])


def build_place_records(rows: list[dict[str, str]]) -> list[dict]:
    records = []
    for row in rows:
        geoid = (row.get("GEOID") or "").zfill(7)
        record = {
            "id": f"place:{geoid}",
            "geoid": geoid,
            "fips": geoid[2:],
            "type": "place",
            "state_geoid": geoid[:2],
            # Place GEOIDs do not embed a county and the Gazetteer
            # does not assign one. UNAVAILABLE, never invented.
            "county_geoid": None,
            "county_assignment": "UNAVAILABLE",
            "parent_geoid": geoid[:2],
            "lsad": row.get("LSAD") or None,
            "funcstat": row.get("FUNCSTAT") or None,
        }
        record.update(_common(row))
        records.append(record)
    return sorted(records, key=lambda r: r["geoid"])


def build_subdivision_records(rows: list[dict[str, str]]) -> list[dict]:
    records = []
    for row in rows:
        geoid = (row.get("GEOID") or "").zfill(10)
        record = {
            "id": f"subdivision:{geoid}",
            "geoid": geoid,
            "fips": geoid[5:],
            "type": "county_subdivision",
            "state_geoid": geoid[:2],
            "county_geoid": geoid[:5],
            "parent_geoid": geoid[:5],
            "funcstat": row.get("FUNCSTAT") or None,
        }
        record.update(_common(row))
        records.append(record)
    return sorted(records, key=lambda r: r["geoid"])


BUILDERS = {
    "states": build_state_records,
    "counties": build_county_records,
    "places": build_place_records,
    "subdivisions": build_subdivision_records,
}


# --------------------------------------------------------------------------
# Shard envelope + writing.
# --------------------------------------------------------------------------

def shard_envelope(kind: str, records: list[dict], as_of: str,
                   state_geoid: str | None = None) -> dict:
    """Wrap records with provenance so every shard is self-describing."""
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": kind,
        "status": "AVAILABLE",
        "state_geoid": state_geoid,
        "as_of": as_of,
        "source": {
            "name": SOURCE_NAME,
            "url": source_url(kind),
            "vintage": GAZETTEER_YEAR,
            "provenance": "OBSERVED",
            "derived_fields": (
                "parent_geoid / state_geoid / county_geoid are DERIVED "
                "by parsing the GEOID; all other fields are copied "
                "from the source file."
            ),
        },
        "count": len(records),
        "disclaimer": DISCLAIMER,
        "records": records,
    }


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        # Compact separators: national shards are bandwidth-sensitive.
        json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def build(out_dir: Path, fixture_dir: Path | None = None,
          states_only: bool = False, as_of: str | None = None) -> dict:
    """Build the registry. Returns a summary dict of what was written."""
    as_of = as_of or date.today().isoformat()
    # Validate the date shape early; a bad as_of poisons provenance.
    date.fromisoformat(as_of)

    states = BUILDERS["states"](load_rows("states", fixture_dir))
    if not states:
        raise ValueError("state file contained no records; refusing to write")
    _write_json(out_dir / "states.json",
                shard_envelope("states", states, as_of))
    summary = {"states": len(states), "shards": {}}
    if states_only:
        return summary

    known_states = {record["geoid"] for record in states}
    for kind in ("counties", "places", "subdivisions"):
        records = BUILDERS[kind](load_rows(kind, fixture_dir))
        by_state: dict[str, list[dict]] = {geoid: [] for geoid in known_states}
        orphans = []
        for record in records:
            bucket = by_state.get(record["state_geoid"])
            if bucket is None:
                # A unit whose state is not in the state file: report
                # it, do not silently drop or invent a state shard.
                orphans.append(record["geoid"])
            else:
                bucket.append(record)
        if orphans:
            raise ValueError(
                f"{kind}: {len(orphans)} record(s) reference a state "
                f"GEOID absent from the state file (first: {orphans[0]}); "
                "refusing to write a registry with orphan units"
            )
        for state_geoid in sorted(by_state):
            _write_json(
                out_dir / state_geoid / f"{kind}.json",
                shard_envelope(kind, by_state[state_geoid], as_of,
                               state_geoid=state_geoid),
            )
        summary["shards"][kind] = {
            "records": len(records),
            "states": len(by_state),
        }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Build the national jurisdiction registry (geography/routing "
            "only; type match is not eligibility) from Census Gazetteer "
            "files into sharded JSON for lazy per-state loading."
        )
    )
    parser.add_argument(
        "--out-dir", type=Path, default=Path("site/data/national"),
        help="output directory (default: site/data/national)",
    )
    parser.add_argument(
        "--fixture-dir", type=Path, default=None,
        help="offline mode: read Gazetteer .txt/.zip files from this "
             "directory instead of downloading from Census",
    )
    parser.add_argument(
        "--states-only", action="store_true",
        help="write only states.json, no per-state shards",
    )
    parser.add_argument(
        "--as-of", default=None, metavar="YYYY-MM-DD",
        help="provenance date stamped on every shard "
             "(default: today)",
    )
    args = parser.parse_args(argv)

    try:
        summary = build(
            out_dir=args.out_dir,
            fixture_dir=args.fixture_dir,
            states_only=args.states_only,
            as_of=args.as_of,
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        print(
            "No registry was certified. If the Census source is "
            "unreachable, record states.json as UNAVAILABLE with the "
            "generation command instead of fabricating data.",
            file=sys.stderr,
        )
        return 1

    print(f"states.json: {summary['states']} state records")
    for kind, info in summary["shards"].items():
        print(f"{kind}: {info['records']} records across "
              f"{info['states']} state shards")
    print(f"written under {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
