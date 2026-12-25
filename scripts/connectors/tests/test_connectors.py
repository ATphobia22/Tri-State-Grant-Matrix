"""Offline unit tests. grants_gov/openfema fixtures are trimmed recordings of
live responses captured 2026-12-25 (token stripped); generic CSV/RSS/Atom
fixtures are synthetic format examples (example.gov), not real listings.
Run: python3 -m unittest discover -s scripts/connectors/tests -v
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
FIXTURES = HERE / "fixtures"

from base import ConnectorError, parse_date  # noqa: E402
from generic import GenericAdapter  # noqa: E402
from grants_gov import GrantsGovAdapter  # noqa: E402
from openfema import OpenFemaAdapter  # noqa: E402
from run_refresh import refresh  # noqa: E402


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class TestGrantsGov(unittest.TestCase):
    def test_normalize_recorded_fixture(self):
        records = GrantsGovAdapter().normalize(load("grants_gov_search2.json"))
        self.assertEqual(len(records), 2)
        first = records[0]
        self.assertTrue(first["opportunity_id"].startswith("grants-gov-"))
        self.assertIn("Flood Mitigation Assistance", first["title"])
        self.assertRegex(first["close_date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(first["evidence_label"], "OBSERVED")
        self.assertIs(first["eligibility_verified"], False)
        self.assertTrue(first["url"].startswith("https://www.grants.gov/search-results-detail/"))

    def test_missing_hits_is_honest_error(self):
        with self.assertRaises(ConnectorError):
            GrantsGovAdapter().normalize({"data": {}})


class TestOpenFema(unittest.TestCase):
    def test_normalize_recorded_fixture_is_observation_not_opportunity(self):
        records = OpenFemaAdapter().normalize(load("openfema_disaster_declarations.json"))
        self.assertEqual(len(records), 2)
        first = records[0]
        self.assertEqual(first["extra"]["record_type"], "observation")
        self.assertIsNone(first["close_date"])  # never invented
        self.assertRegex(first["open_date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(first["jurisdiction_code"], "IN")
        self.assertIs(first["eligibility_verified"], False)


class TestGeneric(unittest.TestCase):
    def test_csv(self):
        adapter = GenericAdapter({"source_id": "ex-csv", "connector_type": "generic_csv",
                                  "feed_url": "https://example.gov/feed.csv", "jurisdiction_code": "IN"})
        records = adapter.normalize((FIXTURES / "generic_feed.csv").read_text())
        self.assertEqual([r["title"] for r in records],
                         ["Example Rural Water Grant", "Example Library Grant"])
        self.assertEqual(records[0]["close_date"], "2027-03-01")
        self.assertIsNone(records[1]["close_date"])

    def test_rss_and_atom(self):
        for name, ctype, title in (("generic_feed.rss", "generic_rss", "Example Broadband Grant"),
                                   ("generic_feed.atom", "generic_rss", "Example Housing Grant")):
            adapter = GenericAdapter({"source_id": "ex-feed", "connector_type": ctype,
                                      "feed_url": "https://example.gov/feed"})
            records = adapter.normalize((FIXTURES / name).read_text())
            self.assertEqual(len(records), 1, name)
            self.assertEqual(records[0]["title"], title)
            self.assertTrue(records[0]["url"].startswith("https://example.gov/"))
            self.assertRegex(records[0]["open_date"], r"^\d{4}-\d{2}-\d{2}$")

    def test_rest_list_path_and_field_map(self):
        adapter = GenericAdapter({
            "source_id": "ex-rest", "connector_type": "generic_rest",
            "feed_url": "https://example.gov/api", "list_path": "data.items",
            "field_map": {"title": "name", "close_date": "due", "url": "link", "opportunity_id": "code"},
        })
        records = adapter.normalize({"data": {"items": [
            {"code": "x1", "name": "Example Grant", "due": "03/15/2027", "link": "https://example.gov/x1"}]}})
        self.assertEqual(records[0]["opportunity_id"], "ex-rest-x1")
        self.assertEqual(records[0]["close_date"], "2027-03-15")

    def test_api_key_config_refused(self):
        with self.assertRaises(ConnectorError):
            GenericAdapter({"source_id": "ex", "connector_type": "generic_rest",
                            "feed_url": "https://example.gov/api", "auth": "api_key"})


class TestEvidenceAndDates(unittest.TestCase):
    def test_write_evidence_snapshot(self):
        adapter = GrantsGovAdapter()
        records = adapter.normalize(load("grants_gov_search2.json"))
        with tempfile.TemporaryDirectory() as tmp:
            evidence = adapter.write_evidence(records, tmp)
            snapshot = json.loads((Path(tmp) / "grants_gov.json").read_text())
            ev_file = json.loads((Path(tmp) / "grants_gov.evidence.json").read_text())
        self.assertEqual(snapshot["record_count"], 2)
        self.assertEqual(snapshot["evidence_label"], "OBSERVED")
        self.assertIs(snapshot["eligibility_verified"], False)
        self.assertIn("T", snapshot["VerifiedAt"])
        self.assertTrue(snapshot["SourceURL"].startswith("https://api.grants.gov/"))
        self.assertEqual(len(evidence), 2)
        self.assertEqual(len(ev_file["evidence"]), 2)
        self.assertTrue(all(e.eligibility_verified is False for e in evidence))

    def test_parse_date_never_invents(self):
        self.assertEqual(parse_date("02/26/2027"), "2027-02-26")
        self.assertEqual(parse_date("2026-12-02T00:00:00.000Z"), "2026-12-02")
        self.assertIsNone(parse_date("not a date"))
        self.assertIsNone(parse_date(None))


class TestRunRefresh(unittest.TestCase):
    def test_dry_run_and_honest_skips_no_network(self):
        registry = {"entries": [
            {"id": "us-fed-grants-gov-search", "params": {"keyword": "flood", "rows": 2}},
            {"id": "needs-key", "connector_type": "generic_rest", "auth": "api_key",
             "feed_url": "https://example.gov/api"},
            {"id": "manual-one", "connector_type": "manual", "auth": "manual"},
            {"id": "listed-only", "url": "https://example.gov/grants"},
            {"id": "generic-no-feed", "connector_type": "generic_rss"},
        ]}
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "registry.json"
            reg.write_text(json.dumps(registry))
            out = Path(tmp) / "out"
            report = refresh(reg, out, out / "connector-state.json", dry_run=True)
            self.assertFalse(out.exists())  # dry-run writes nothing
        self.assertEqual(report["summary"], {"ran": 1, "skipped": 4, "errors": 0})
        reasons = " ".join(s["reason"] for s in report["skipped"])
        self.assertIn("not-connected", reasons)
        self.assertTrue(report["ran"][0]["dry_run"])


if __name__ == "__main__":
    unittest.main()
