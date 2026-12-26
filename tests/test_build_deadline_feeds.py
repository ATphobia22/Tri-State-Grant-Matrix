"""Tests for scripts/alerts/build_deadline_feeds.py (stdlib unittest).

Run from repo root:  python -m unittest discover -s tests -v
"""
import importlib.util
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "build_deadline_feeds", ROOT / "scripts" / "alerts" / "build_deadline_feeds.py")
feeds = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = feeds
SPEC.loader.exec_module(feeds)

TODAY = date(2026, 12, 25)
NOW = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)

DISCOVERY = {
    "flood mitigation": {"checked": "2026-12-25T19:21:27+00:00", "hits": [
        {"id": "1", "title": "Soon & <b>bold</b>", "agency": "FEMA", "closeDate": "12/30/2026"},
        {"id": "2", "title": "Undated", "agency": "X", "closeDate": ""},
        {"id": "3", "title": "Far future placeholder", "agency": "NSF", "closeDate": "10/02/2076"},
        {"id": "4", "title": "Past", "agency": "X", "closeDate": "01/01/2026"},
    ]},
    "water": {"checked": "2026-12-25T19:21:28+00:00", "hits": [
        {"id": "1", "title": "Soon & <b>bold</b>", "agency": "FEMA", "closeDate": "12/30/2026"},
        {"id": "2", "title": "Undated", "agency": "X", "closeDate": ""},
    ]},
}
CATALOG = {"as_of": "2026-12-19", "programs": [
    {"id": "KY-X", "name": "Conflict, program; one", "deadline": "2027-01-30",
     "status": "CONFLICT — pages disagree; safe date shown",
     "official": "https://example.gov/x", "deadline_checked": "2026-12-19",
     "scope": "KY", "sector": "Housing"},
    {"id": "NO-DATE", "name": "Ongoing", "deadline": None, "status": "Year-round"},
    {"id": "BAD", "name": "Bad date", "deadline": "Jan 30 2027", "status": "?"},
]}


def write_json(tmp, name, obj):
    p = Path(tmp) / name
    p.write_text(json.dumps(obj), encoding="utf-8")
    return str(p)


class LoadTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.disc = write_json(self.tmp.name, "discovery.json", DISCOVERY)
        self.cat = write_json(self.tmp.name, "catalog.json", CATALOG)

    def tearDown(self):
        self.tmp.cleanup()

    def test_discovery_dedupes_and_counts_undated_once(self):
        rows, unavailable = feeds.load_discovery(self.disc)
        self.assertEqual(unavailable, 1)  # id 2, counted once across topics
        soon = [r for r in rows if r.ident == "1"][0]
        self.assertEqual(soon.topics, ["flood mitigation", "water"])

    def test_catalog_unavailable_never_invented(self):
        rows, unavailable = feeds.load_catalog(self.cat)
        self.assertEqual([r.ident for r in rows], ["KY-X"])
        self.assertEqual(unavailable, 2)  # null + unparseable

    def test_select_excludes_past_and_beyond_horizon(self):
        disc, _ = feeds.load_discovery(self.disc)
        cat, _ = feeds.load_catalog(self.cat)
        items, past, beyond = feeds.select(disc + cat, TODAY, 400)
        self.assertEqual([i.ident for i in items], ["1", "KY-X"])
        self.assertEqual((past, beyond), (1, 1))  # 2026-01-01 past, 2076 beyond


class FeedTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        disc, _ = feeds.load_discovery(write_json(self.tmp.name, "d.json", DISCOVERY))
        cat, _ = feeds.load_catalog(write_json(self.tmp.name, "c.json", CATALOG))
        self.items, _, _ = feeds.select(disc + cat, TODAY, 400)

    def tearDown(self):
        self.tmp.cleanup()

    def test_rss_valid_escaped_and_guid_tracks_date(self):
        rss = feeds.build_rss(self.items, TODAY, NOW, "https://example.org/", "counts")
        root = ET.fromstring(rss)
        titles = [i.findtext("title") for i in root.findall(".//item")]
        self.assertIn("Deadline 2026-12-30 — Soon & <b>bold</b>", titles)
        self.assertIn("CONFLICT", rss)  # catalog status verbatim
        moved = feeds.Deadline(**{**self.items[0].__dict__, "when": date(2027, 1, 5)})
        self.assertNotEqual(self.items[0].guid, moved.guid)   # date change re-alerts
        self.assertEqual(self.items[0].uid, moved.uid)        # calendar event updates

    def test_ics_alarms_folding_and_escaping(self):
        ics = feeds.build_ics(self.items, TODAY, NOW, "counts")
        self.assertEqual(ics.count("BEGIN:VEVENT"), 2)
        self.assertEqual(ics.count("TRIGGER:-P7D"), 2)
        self.assertEqual(ics.count("TRIGGER:-P1D"), 2)
        self.assertIn("DTSTART;VALUE=DATE:20261230", ics)
        self.assertIn("Conflict\\, program\\; one", ics)
        for line in ics.split("\r\n"):
            self.assertLessEqual(len(line.encode("utf-8")), 75)

    def test_regeneration_is_churn_free(self):
        out = Path(self.tmp.name) / "alerts.xml"
        first = feeds.build_rss(self.items, TODAY, NOW, "https://example.org/", "c")
        later = feeds.build_rss(self.items, TODAY,
                                datetime(2026, 12, 26, tzinfo=timezone.utc),
                                "https://example.org/", "c")
        self.assertTrue(feeds.write_if_changed(out, first))
        self.assertFalse(feeds.write_if_changed(out, later))  # timestamp-only diff

    def test_main_end_to_end(self):
        rss, ics = Path(self.tmp.name) / "a.xml", Path(self.tmp.name) / "d.ics"
        rc = feeds.main(["--discovery", write_json(self.tmp.name, "d2.json", DISCOVERY),
                         "--catalog", write_json(self.tmp.name, "c2.json", CATALOG),
                         "--out-rss", str(rss), "--out-ics", str(ics),
                         "--today", "2026-12-25"])
        self.assertEqual(rc, 0)
        self.assertTrue(rss.exists() and ics.exists())


if __name__ == "__main__":
    unittest.main()
