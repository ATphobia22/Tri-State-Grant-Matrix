#!/usr/bin/env python3
"""Tests for the connector registry manifests and their builder.

Run from the repo root (or anywhere; paths resolve from this file):

    python3 -m unittest scripts.connectors.test_build_registry_manifests
    python3 scripts/connectors/test_build_registry_manifests.py

Counts are pinned to the live registry as_of 2026-12-25
(52 jurisdictions x 14 categories = 728 entries, 702 registered,
26 UNAVAILABLE; 34 federal entries; +1 GA supplemental = 763 sources).
Update the pinned counts when the registry itself changes.
"""

from __future__ import annotations

import collections
import importlib.util
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
REGISTRY_DIR = Path(os.environ.get("REGISTRY_DIR", REPO_ROOT / "data" / "registry"))
SCHEMA_PATH = REPO_ROOT / "schemas" / "connector-manifest.schema.json"

_spec = importlib.util.spec_from_file_location(
    "build_registry_manifests", HERE / "build_registry_manifests.py")
builder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(builder)

SOURCE_FIELDS = {
    "source_id", "jurisdiction_code", "jurisdiction_fips", "category", "name",
    "base_url", "registry_url", "auth_type", "env_key_name", "refresh_hours",
    "target_tables", "connector", "verification_level", "evidence_label",
    "connection_status", "supplemental", "official", "discovered_via",
    "verified_live_date", "notes", "registry_notes",
}
CONNECTORS = {"grants_gov", "openfema", "usaspending", "census",
              "generic_rest", "generic_csv", "generic_rss", "manual_review"}
CATEGORIES = {
    "grants_spoc", "emergency_management", "housing_community",
    "transportation", "environment_water", "agriculture", "education",
    "health_human_services", "economic_development", "library_archives",
    "energy", "broadband", "governor_legislature", "open_data",
}
ENV_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]{16,}"),
    re.compile(r"[A-Za-z0-9+/=_-]{48,}"),  # long opaque token
]


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class RegistryManifestsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = load(REGISTRY_DIR / "index.json")
        cls.state_files = sorted((REGISTRY_DIR / "states").glob("*.json"))
        cls.federal_files = sorted((REGISTRY_DIR / "federal").glob("*.json"))
        cls.states = {p.stem: load(p) for p in cls.state_files}
        cls.federal = {p.name: load(p) for p in cls.federal_files}
        cls.all_sources = (
            [s for m in cls.states.values() for s in m["sources"]]
            + [{k: v for k, v in m.items() if k in SOURCE_FIELDS}
               for m in cls.federal.values()]
        )

    # -- counts / layout ----------------------------------------------------
    def test_counts(self):
        self.assertEqual(len(self.state_files), 52)
        c = self.index["counts"]
        self.assertEqual(c["states"], 52)
        self.assertEqual(c["state_registry_entries"], 728)   # 52 x 14
        self.assertEqual(c["state_registered"], 702)
        self.assertEqual(c["state_unavailable"], 26)
        self.assertEqual(c["supplemental_sources"], 1)
        self.assertEqual(c["state_sources_total"], 729)      # 728 + 1 supplemental
        self.assertEqual(c["federal_sources"], 34)
        self.assertEqual(c["federal_registered"], 33)
        self.assertEqual(c["federal_unavailable"], 1)
        self.assertEqual(c["total_sources"], 763)
        self.assertEqual(len(self.federal_files), 34)
        self.assertEqual(len(self.all_sources), 763)
        for code, manifest in self.states.items():
            self.assertEqual(manifest["counts"]["registry_entries"], 14, code)
            self.assertEqual(manifest["counts"]["sources"],
                             len(manifest["sources"]), code)

    def test_worked_templates_exist(self):
        for name in ("grants_gov.json", "fema_openfema.json",
                     "census_tigerweb.json", "usaspending.json", "sam_gov.json"):
            self.assertIn(name, self.federal)
        self.assertIn("GA", self.states)
        self.assertIn("IN", self.states)

    def test_index_files_match_disk(self):
        self.assertEqual(sorted(self.index["files"]["states"]),
                         [f"states/{p.name}" for p in self.state_files])
        self.assertEqual(sorted(self.index["files"]["federal"]),
                         [f"federal/{p.name}" for p in self.federal_files])

    # -- schema-ish validation ----------------------------------------------
    def test_source_shape_and_enums(self):
        for s in self.all_sources:
            self.assertEqual(set(s), SOURCE_FIELDS, s["source_id"])
            self.assertIn(s["connector"], CONNECTORS, s["source_id"])
            self.assertIn(s["category"], CATEGORIES, s["source_id"])
            self.assertIn(s["auth_type"], {"none", "api_key", "oauth2"})
            self.assertIn(s["evidence_label"], {"OBSERVED", "DERIVED", "UNAVAILABLE"})
            self.assertIn(s["verification_level"], {"connected", "listed", "unavailable"})
            self.assertRegex(s["jurisdiction_code"], r"^[A-Z]{2}$")
            self.assertRegex(s["jurisdiction_fips"], r"^[0-9]{2}$")
            self.assertIsInstance(s["refresh_hours"], int)
            self.assertGreaterEqual(s["refresh_hours"], 1)
            self.assertTrue(s["target_tables"])
            self.assertTrue(s["notes"])
            # evidence label mirrors verification level, nothing more
            self.assertEqual(s["evidence_label"], {
                "connected": "OBSERVED", "listed": "DERIVED",
                "unavailable": "UNAVAILABLE"}[s["verification_level"]])

    def test_json_schema_if_available(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed; manual shape checks cover this")
        schema = load(SCHEMA_PATH)
        validator = jsonschema.Draft202012Validator(schema)
        for path in [REGISTRY_DIR / "index.json", *self.state_files, *self.federal_files]:
            errors = sorted(validator.iter_errors(load(path)), key=str)
            self.assertEqual(errors, [], f"{path.name}: {[e.message for e in errors]}")

    def test_honesty_on_every_manifest(self):
        manifests = [self.index, *self.states.values(), *self.federal.values()]
        for m in manifests:
            self.assertIn("not proof", m["honesty"])
            self.assertIn("eligibility", m["honesty"])
            self.assertTrue(m["generated_at"])
            self.assertEqual(m["as_of"], "2026-12-25")

    # -- dedupe ---------------------------------------------------------------
    def test_no_duplicate_source_ids(self):
        ids = [s["source_id"] for s in self.all_sources]
        dupes = [sid for sid, n in collections.Counter(ids).items() if n > 1]
        self.assertEqual(dupes, [])
        self.assertEqual(self.index["dedupe_report"]["duplicate_source_ids"], [])

    def test_shared_urls_reported_not_dropped(self):
        by_url = collections.defaultdict(list)
        for s in self.all_sources:
            if s["registry_url"]:
                by_url[s["registry_url"]].append(s["source_id"])
        actual = {url: sorted(ids) for url, ids in by_url.items() if len(ids) > 1}
        reported = {g["registry_url"]: g["source_ids"]
                    for g in self.index["dedupe_report"]["shared_url_groups"]}
        self.assertEqual(actual, reported)
        self.assertEqual(self.index["dedupe_report"]["duplicates_removed"], 0)
        # shared-URL entries are distinct categories of one agency, kept whole
        by_id = {s["source_id"]: s for s in self.all_sources}
        for ids in actual.values():
            cats = [by_id[i]["category"] for i in ids]
            self.assertEqual(len(cats), len(set(cats)), ids)

    # -- Georgia --------------------------------------------------------------
    def test_georgia_dca_gefa_dbhdd_once_each(self):
        ga = self.states["GA"]["sources"]
        self.assertEqual(len(ga), 15)  # 14 registry + 1 supplemental
        for needle, url, supplemental in (
            ("Community Affairs", "https://dca.georgia.gov/", False),   # DCA, housing
            ("Environmental Finance Authority", "https://gefa.georgia.gov/", False),  # GEFA, energy
            ("Behavioral Health and Developmental Disabilities",
             "https://dbhdd.georgia.gov/", True),                       # DBHDD supplemental
        ):
            matches = [s for s in ga if s["base_url"] == url]
            self.assertEqual(len(matches), 1, url)
            self.assertIn(needle, matches[0]["name"])
            self.assertIs(matches[0]["supplemental"], supplemental)
        dbhdd = [s for s in ga if s["supplemental"]][0]
        self.assertEqual(dbhdd["category"], "health_human_services")
        self.assertEqual(dbhdd["connector"], "manual_review")
        self.assertEqual(dbhdd["verification_level"], "listed")
        self.assertIsNone(dbhdd["registry_url"])  # not in live registry
        self.assertIn("not in the live registry", dbhdd["notes"].lower())
        # registry health entry (DPH) is still there, distinct from DBHDD
        dph = [s for s in ga if s["base_url"] == "https://dph.georgia.gov/"]
        self.assertEqual(len(dph), 1)
        self.assertFalse(dph[0]["supplemental"])

    # -- secrets: env names only ------------------------------------------------
    def test_env_names_only_no_secret_values(self):
        with_env = [s for s in self.all_sources if s["env_key_name"] is not None]
        self.assertEqual(len(with_env), 1)  # SAM.gov only
        sam = with_env[0]
        self.assertEqual(sam["source_id"], "us-fed-sam-gov-assistance-listings")
        self.assertEqual(sam["env_key_name"], "FED_SAM_GOV_API_KEY")
        self.assertEqual(sam["auth_type"], "api_key")
        self.assertEqual(sam["connection_status"], "not_connected")
        for s in self.all_sources:
            if s["env_key_name"] is not None:
                self.assertRegex(s["env_key_name"], ENV_NAME_RE)
            if s["auth_type"] == "none":
                self.assertIsNone(s["env_key_name"], s["source_id"])
        for path in [REGISTRY_DIR / "index.json", *self.state_files, *self.federal_files]:
            # Strip URLs first: long official URL paths are not secrets.
            text = re.sub(r"https?://\S+", "", path.read_text(encoding="utf-8"))
            for pattern in SECRET_PATTERNS:
                self.assertIsNone(pattern.search(text),
                                  f"secret-looking value in {path.name}: {pattern.pattern}")

    # -- UNAVAILABLE handling ---------------------------------------------------
    def test_unavailable_handling(self):
        unavailable = [s for s in self.all_sources if s["evidence_label"] == "UNAVAILABLE"]
        self.assertEqual(len(unavailable), 27)  # 26 state + 1 federal
        for s in unavailable:
            self.assertIsNone(s["base_url"], s["source_id"])
            self.assertIsNone(s["registry_url"], s["source_id"])
            self.assertEqual(s["connector"], "manual_review")
            self.assertEqual(s["verification_level"], "unavailable")
            self.assertEqual(s["connection_status"], "unavailable")
            self.assertIsNone(s["env_key_name"])
        in_spoc = [s for s in self.states["IN"]["sources"]
                   if s["category"] == "grants_spoc"][0]
        self.assertEqual(in_spoc["evidence_label"], "UNAVAILABLE")
        self.assertIsNone(in_spoc["base_url"])

    # -- known connectors / refresh rules ---------------------------------------
    def test_known_federal_connectors(self):
        grants = self.federal["grants_gov.json"]
        self.assertEqual(grants["connector"], "grants_gov")
        self.assertEqual(grants["source_id"], "us-fed-grants-gov-search")
        self.assertEqual(grants["refresh_hours"], 6)
        self.assertEqual(grants["target_tables"], ["FundingOpportunity", "SourceEvidence"])
        self.assertEqual(grants["auth_type"], "none")

        fema = self.federal["fema_openfema.json"]
        self.assertEqual(fema["connector"], "openfema")
        self.assertEqual(fema["source_id"], "us-fed-fema-grants-mitigation")
        self.assertIn("fema.gov/grants", fema["registry_url"])  # hub preserved
        self.assertIn("openfema", fema["notes"].lower())

        census = self.federal["census_tigerweb.json"]
        self.assertEqual(census["connector"], "census")
        self.assertEqual(census["source_id"], "us-fed-census-acs-tiger")

        self.assertEqual(self.federal["usaspending.json"]["connector"], "usaspending")
        for name in ("grants_gov.json", "fema_openfema.json",
                     "census_tigerweb.json", "usaspending.json"):
            self.assertEqual(self.federal[name]["connection_status"], "ready_no_auth", name)
            self.assertIsNone(self.federal[name]["env_key_name"], name)

    def test_refresh_rules(self):
        for s in self.all_sources:
            if s["source_id"] == "us-fed-grants-gov-search":
                self.assertEqual(s["refresh_hours"], 6)
            elif s["category"] in ("grants_spoc", "emergency_management"):
                self.assertEqual(s["refresh_hours"], 24, s["source_id"])
            else:
                self.assertEqual(s["refresh_hours"], 168, s["source_id"])


class BuilderUnitTest(unittest.TestCase):
    def entry(self, **over):
        base = {"id": "us-ga-energy", "state": "GA", "state_fips": "13",
                "category": "energy", "name": "Example", "url": "https://example.gov/",
                "domain": "example.gov", "official": True, "discovered_via": "test",
                "verified_live_date": "2026-12-25", "verification_level": "listed",
                "notes": "n"}
        base.update(over)
        return base

    def test_unavailable_entry_never_invents_url(self):
        s = builder.entry_to_source(self.entry(
            url=None, name=None, verification_level="unavailable"))
        self.assertIsNone(s["base_url"])
        self.assertEqual(s["connector"], "manual_review")
        self.assertEqual(s["evidence_label"], "UNAVAILABLE")

    def test_generic_connector_only_on_clear_signal(self):
        self.assertEqual(builder.entry_to_source(
            self.entry(url="https://example.gov/feed.rss"))["connector"], "generic_rss")
        self.assertEqual(builder.entry_to_source(
            self.entry(url="https://example.gov/data.csv"))["connector"], "generic_csv")
        self.assertEqual(builder.entry_to_source(
            self.entry(url="https://example.gov/grants"))["connector"], "manual_review")

    def test_supplemental_encoded_and_regeneration_keeps_it(self):
        shards = [
            {"state": "US", "state_fips": "00", "as_of": "2026-12-25",
             "entries": [self.entry(id="us-fed-example", state="US", state_fips="00")]},
            {"state": "GA", "state_fips": "13", "as_of": "2026-12-25",
             "entries": [self.entry()]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            index = builder.build(shards, Path(tmp), "test",
                                  generated_at="2026-12-25T00:00:00Z")
            ga = load(Path(tmp) / "states" / "GA.json")["sources"]
            dbhdd = [s for s in ga if "dbhdd" in (s["base_url"] or "")]
            self.assertEqual(len(dbhdd), 1)
            self.assertTrue(dbhdd[0]["supplemental"])
            self.assertEqual(index["counts"]["supplemental_sources"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
