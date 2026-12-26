#!/usr/bin/env python3
"""Tests for build_national_registry.py using the tiny inline fixture.

The fixture under fixtures/ is SYNTHETIC (state FIPS 99/98, "Example
State") -- it exists only to exercise parsing, GEOID hierarchy, and
sharding offline. It is not real Census data and must never be
published as registry data.

Run:  python3 -m unittest scripts/national/test_build_national_registry.py
  or: python3 scripts/national/test_build_national_registry.py
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures"

_spec = importlib.util.spec_from_file_location(
    "build_national_registry", HERE / "build_national_registry.py"
)
registry = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(registry)

AS_OF = "2026-12-25"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class BuildNationalRegistryTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out = Path(self._tmp.name) / "national"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def build_full(self) -> dict:
        return registry.build(
            out_dir=self.out, fixture_dir=FIXTURES, as_of=AS_OF
        )

    def test_full_build_writes_states_and_per_state_shards(self) -> None:
        summary = self.build_full()
        self.assertEqual(summary["states"], 2)
        self.assertEqual(summary["shards"]["counties"]["records"], 3)
        self.assertEqual(summary["shards"]["places"]["records"], 2)
        self.assertEqual(summary["shards"]["subdivisions"]["records"], 2)
        for fips in ("99", "98"):
            for kind in ("counties", "places", "subdivisions"):
                self.assertTrue((self.out / fips / f"{kind}.json").is_file())

    def test_states_index_is_lazy_loading_ready(self) -> None:
        self.build_full()
        payload = _load(self.out / "states.json")
        self.assertEqual(payload["kind"], "states")
        self.assertEqual(payload["count"], 2)
        by_geoid = {r["geoid"]: r for r in payload["records"]}
        example = by_geoid["99"]
        self.assertEqual(example["name"], "Example State")
        self.assertEqual(example["type"], "state")
        self.assertIsNone(example["parent_geoid"])
        # Shard paths are relative so the client can lazy-load one state.
        self.assertEqual(example["shards"]["counties"], "99/counties.json")
        self.assertEqual(example["shards"]["places"], "99/places.json")
        self.assertEqual(
            example["shards"]["subdivisions"], "99/subdivisions.json"
        )

    def test_geoid_hierarchy_state_county_unit(self) -> None:
        self.build_full()
        counties = _load(self.out / "99" / "counties.json")["records"]
        alpha = next(r for r in counties if r["geoid"] == "99001")
        self.assertEqual(alpha["state_geoid"], "99")
        self.assertEqual(alpha["parent_geoid"], "99")

        subdivisions = _load(self.out / "99" / "subdivisions.json")["records"]
        township = subdivisions[0]
        self.assertEqual(township["geoid"], "9900100001")
        self.assertEqual(township["county_geoid"], "99001")
        self.assertEqual(township["parent_geoid"], "99001")
        self.assertEqual(township["state_geoid"], "99")

    def test_shards_contain_only_their_own_state(self) -> None:
        self.build_full()
        for fips in ("99", "98"):
            for kind in ("counties", "places", "subdivisions"):
                payload = _load(self.out / fips / f"{kind}.json")
                self.assertEqual(payload["state_geoid"], fips)
                for record in payload["records"]:
                    self.assertEqual(record["state_geoid"], fips)
                    self.assertTrue(record["geoid"].startswith(fips))

    def test_place_county_is_unavailable_not_invented(self) -> None:
        self.build_full()
        places = _load(self.out / "99" / "places.json")["records"]
        city = places[0]
        self.assertEqual(city["geoid"], "9900100")
        self.assertEqual(city["parent_geoid"], "99")
        self.assertIsNone(city["county_geoid"])
        self.assertEqual(city["county_assignment"], "UNAVAILABLE")

    def test_every_shard_carries_source_as_of_and_disclaimer(self) -> None:
        self.build_full()
        shard_paths = [self.out / "states.json"] + sorted(
            self.out.glob("*/*.json")
        )
        self.assertGreater(len(shard_paths), 1)
        for path in shard_paths:
            payload = _load(path)
            self.assertEqual(payload["schema_version"], "v3-national")
            self.assertEqual(payload["status"], "AVAILABLE")
            self.assertEqual(payload["as_of"], AS_OF)
            self.assertEqual(payload["count"], len(payload["records"]))
            self.assertTrue(
                payload["source"]["url"].startswith("https://www2.census.gov/")
            )
            self.assertEqual(payload["source"]["provenance"], "OBSERVED")
            self.assertIn("not an eligibility", payload["disclaimer"])
            for record in payload["records"]:
                self.assertEqual(record["provenance"], "OBSERVED")

    def test_states_only_writes_no_shards(self) -> None:
        summary = registry.build(
            out_dir=self.out, fixture_dir=FIXTURES,
            states_only=True, as_of=AS_OF,
        )
        self.assertEqual(summary["states"], 2)
        self.assertEqual(summary["shards"], {})
        self.assertTrue((self.out / "states.json").is_file())
        self.assertEqual(list(self.out.glob("*/*.json")), [])

    def test_missing_fixture_file_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(FileNotFoundError):
                registry.build(
                    out_dir=self.out, fixture_dir=Path(empty), as_of=AS_OF
                )

    def test_bad_as_of_rejected(self) -> None:
        with self.assertRaises(ValueError):
            registry.build(
                out_dir=self.out, fixture_dir=FIXTURES, as_of="25-12-2026"
            )

    def test_state_equivalent_types(self) -> None:
        rows = [
            {"USPS": "DC", "GEOID": "11", "NAME": "District of Columbia"},
            {"USPS": "PR", "GEOID": "72", "NAME": "Puerto Rico"},
            {"USPS": "IN", "GEOID": "18", "NAME": "Indiana"},
        ]
        types = {r["geoid"]: r["type"]
                 for r in registry.build_state_records(rows)}
        self.assertEqual(types, {"11": "district", "72": "territory",
                                 "18": "state"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
