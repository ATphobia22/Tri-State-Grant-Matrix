"""Jurisdiction breakdown + applicant-types catalog contract.

Landing order matters: run
  node scripts/backfill-applicant-types.mjs --write
in the same commit as these files, or the catalog assertions below
fail on purpose (applicant_types must be present on every program:
a reviewed list, or null for not-yet-reviewed — never absent/guessed).
"""
import json
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOCAB = {
    "county", "city", "town", "village", "township", "special_district",
    "nonprofit", "tribal", "state_agency", "individual", "business",
}
FIPS = {"18129", "18163", "18051", "18173", "17193", "17059", "17185", "21101", "21225"}


class JurisdictionsContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT / "site/data/jurisdictions.json").read_text())
        cls.catalog = json.loads((ROOT / "site/data/catalog.json").read_text())
        cls.reviewed = json.loads(
            (ROOT / "scripts/applicant-types-reviewed.json").read_text())

    def test_120_units_nine_counties_unique_ids(self):
        units = self.data["jurisdictions"]
        self.assertEqual(len(units), 120)
        self.assertEqual(len({u["id"] for u in units}), 120)
        self.assertEqual({c["county_fips"] for c in self.data["counties"]}, FIPS)
        for u in units:
            self.assertIn(u["type"], ("county", "city", "town", "village", "township"))
            self.assertTrue(u["sources"], u["id"])
            date.fromisoformat(u["as_of"])
            # Population is never invented: null unless a cited figure is loaded.
            self.assertIsNone(u["population"], u["id"])

    def test_kentucky_and_wabash_have_no_townships(self):
        for u in self.data["jurisdictions"]:
            if u["state"] == "KY":
                self.assertNotEqual(u["type"], "township", u["id"])
            if u["county_fips"] == "17185":  # Wabash County, IL: precincts
                self.assertNotEqual(u["type"], "township", u["id"])
        for c in self.data["counties"]:
            units = [u for u in self.data["jurisdictions"]
                     if u["county_fips"] == c["county_fips"]]
            for t in ("city", "town", "village", "township"):
                self.assertEqual(c["counts"][t],
                                 len([u for u in units if u["type"] == t]),
                                 f"{c['name']} {t}")
            if c["counts"]["township"] == 0:
                self.assertEqual(c["townships"], [], c["name"])
                self.assertTrue(c["note"], c["name"])

    def test_mount_vernon_official_source_enrichment(self):
        # City of Mount Vernon CivicPlus site verified 2026-12-24
        # (docs/mount-vernon-civicplus.md). Routing facts only —
        # never programs/deadlines/eligibility inferred from city pages.
        unit = next(u for u in self.data["jurisdictions"]
                    if u["id"] == "in-posey-city-mount-vernon")
        self.assertEqual(unit["official_website"],
                         "https://in-mountvernon.civicplus.com/")
        self.assertEqual(unit["as_of"], "2026-12-24")
        self.assertIn("520 Main St.", unit["city_hall"]["address"])
        self.assertTrue(unit["city_hall"]["source_url"].startswith(
            "https://in-mountvernon.civicplus.com/"))
        self.assertTrue(unit["grant_routing"])
        for row in unit["grant_routing"]:
            self.assertTrue(row["topic"] and row["office"] and row["detail"])
            self.assertTrue(row["source_url"].startswith(
                "https://in-mountvernon.civicplus.com/"), row)
        # Floodplain routing must stay honestly unavailable: the city
        # site publishes no floodplain administrator/NFIP page.
        storm = next(r for r in unit["grant_routing"]
                     if "storm" in r["topic"])
        self.assertIn("UNAVAILABLE", storm["detail"])

    def test_catalog_applicant_types_contract(self):
        for p in self.catalog["programs"]:
            self.assertIn("applicant_types", p,
                          p["id"] + ": run scripts/backfill-applicant-types.mjs --write")
            types = p["applicant_types"]
            if types is None:
                self.assertIsNone(p["applicant_types_reviewed"], p["id"])
            else:
                self.assertTrue(types, p["id"])
                self.assertLessEqual(set(types), VOCAB, p["id"])
                date.fromisoformat(p["applicant_types_reviewed"])

    def test_reviewed_mapping_matches_catalog(self):
        ids = {p["id"] for p in self.catalog["programs"]}
        for pid, entry in self.reviewed["reviewed"].items():
            self.assertIn(pid, ids, pid)
            self.assertLessEqual(set(entry["applicant_types"]), VOCAB, pid)
            program = next(p for p in self.catalog["programs"] if p["id"] == pid)
            self.assertEqual(program["applicant_types"], entry["applicant_types"], pid)

    def test_every_deadline_program_is_classified(self):
        # Deadline-bearing first: each one is either reviewed or named
        # with a reason in deadline_bearing_not_yet_reviewed. A new
        # deadline program from a catalog refresh fails here until a
        # human classifies it — that is the point.
        classified = set(self.reviewed["reviewed"]) | set(
            self.reviewed["deadline_bearing_not_yet_reviewed"])
        for p in self.catalog["programs"]:
            if p["deadline"]:
                self.assertIn(p["id"], classified, p["id"])


if __name__ == "__main__":
    unittest.main()
