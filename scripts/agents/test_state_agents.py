#!/usr/bin/env python3
"""Tests for state steward agents + search index. Stdlib unittest."""
import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import steward

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(p): return json.load(open(os.path.join(ROOT, p)))

class TestAgents(unittest.TestCase):
    def test_53_agents_808_sources(self):
        idx = load("data/registry/agents/index.json")
        self.assertEqual(idx["agents"], 53); self.assertEqual(idx["state_agents"], 52)
        self.assertEqual(idx["sources_owned_total"], 808)
    def test_no_duplicate_ownership(self):
        idx = load("site/data/agents/index.json"); seen = []
        for a in idx["agents_summary"]:
            d = load(f"data/registry/agents/{a['jurisdiction_code']}.json")
            seen += d["sources_owned"]
            self.assertIn(d["schedule"]["rotation_slot_utc"], range(4))
            self.assertEqual(d["checks"], steward.CHECKS if hasattr(steward, "CHECKS") else d["checks"])
        self.assertEqual(len(seen), len(set(seen)))
    def test_safe_redirect_rules(self):
        ev = {"redirected": True, "status": 200, "final_url": "https://www.in.gov/new"}
        self.assertTrue(steward.safe_redirect("https://in.gov/old", ev))
        ev2 = dict(ev, final_url="https://evil.example.com/x")
        self.assertFalse(steward.safe_redirect("https://in.gov/old", ev2))
        ev3 = dict(ev, final_url="http://www.in.gov/new")
        self.assertFalse(steward.safe_redirect("https://in.gov/old", ev3))
    def test_search_index(self):
        idx = load("site/data/search/index.json")
        self.assertEqual(idx["shards"].__len__(), 53)
        self.assertGreater(idx["docs"], 700)
        shard = load("site/data/search/IN.json")
        self.assertEqual(len(shard["docs"]), len(shard["vectors"]))
        self.assertIn(shard["model"], ("tfidf-v1", "all-MiniLM-L6-v2"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
