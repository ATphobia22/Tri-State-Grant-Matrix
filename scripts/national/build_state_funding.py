#!/usr/bin/env python3
"""Build the state funding programs dataset (i-CARE GODFirst Edition).

Source of truth: data/registry/state-funding-source.json — 367 state
funding programs researched 2026-12-26 across all 52 states/DC/PR
(6-8 per jurisdiction; 294 human_verified, 73 listed). A source
catalog / successful page open is never proof of eligibility,
coverage, deadlines, or amounts; missing deadline = UNAVAILABLE
with the published cadence, never invented. Revolving-loan (SRF)
programs are labeled loans, never pure grants.

Outputs:
  site/data/state-funding/<XX>.json   one shard per jurisdiction
  site/data/state-funding/index.json  totals + geography completeness
  site/data/state-funding/manifest.json  SHA-256 per file
  data/registry/state-funding.json    combined mirror

Geography counts (counties/places/subdivisions per state) come from
the Census 2024 Gazetteer national manifest, proving township/city
completeness alongside the funding depth.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

SCHEMA = "icare.state_funding.v1"
PLATFORM = "i-CARE GODFirst Edition"
HONESTY = (
    "Listed/human_verified describe source identity/category evidence only — "
    "never proof of facilities, coverage, program eligibility, deadlines, or "
    "amounts. Verify in the official NOFO/source. Missing deadline = "
    "UNAVAILABLE with published cadence, never invented. Revolving-loan "
    "programs (e.g. SRF) are loans, not grants."
)
FUNDING_LABELS = {
    "discretionary_grant": "Grant (discretionary)",
    "formula_grant": "Grant (formula)",
    "revolving_loan": "Loan (revolving / SRF) — not a grant",
    "mixed": "Mixed grant + loan",
    "credit": "Tax credit / credit",
}
# Keyword normalization of free-text research categories into groups.
GROUP_RULES = [
    ("water_srf", ("srf", "water_wastewater", "drinking water", "clean water")),
    ("broadband", ("broadband",)),
    ("housing_cdbg", ("cdbg", "housing")),
    ("hazard_mitigation", ("hazard", "flood", "ema", "wildfire", "coastal", "drought", "resilience")),
    ("agriculture", ("agricultur", "food security")),
    ("health", ("health",)),
    ("historic_preservation", ("historic",)),
    ("energy", ("energy",)),
    ("rural_community", ("rural", "community", "municipal", "small-town", "small town", "tribal", "native")),
]


def category_group(category: str, program_id: str = "") -> str:
    # DE Community Water Quality Improvement is a CWSRF grant set-aside,
    # explicitly "not SRF loan" in its evidence note.
    if program_id == "de-community-water-quality-improvement":
        return "water_quality_grant"
    low = (category or "").lower()
    for group, keys in GROUP_RULES:
        if any(k in low for k in keys):
            return group
    return "other"


def enrich(rec: dict, collisions: dict) -> dict:
    out = dict(rec)
    out["category_group"] = category_group(rec.get("category", ""), rec.get("id", ""))
    out["funding_label"] = FUNDING_LABELS.get(rec.get("funding_type"), rec.get("funding_type"))
    out["deadline_label"] = rec.get("deadline") or "UNAVAILABLE"
    refs = collisions.get(rec["id"], [])
    out["existing_refs"] = refs
    out["already_in_matrix"] = any(r.get("layer", "").startswith("matrix:") for r in refs)
    out["eligibility_verified"] = False
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="repo root")
    args = ap.parse_args()
    root = Path(args.root)
    source = json.loads((root / "data/registry/state-funding-source.json").read_text(encoding="utf-8"))
    programs = source["programs"]
    collisions = {c["id"]: c["existing"] for c in source.get("collisions", [])}
    states_doc = json.loads((root / "site/data/national/states.json").read_text(encoding="utf-8"))
    manifest_nat = json.loads((root / "site/data/national/manifest.json").read_text(encoding="utf-8"))
    geo = {}
    fips_to_code = {s["fips"]: s["usps"] for s in states_doc["records"]}
    for shard in manifest_nat["shards"]:
        fips, kind = shard["path"].split("/")[0], shard["kind"]
        code = fips_to_code.get(fips)
        if code:
            geo.setdefault(code, {})[kind] = shard["count"]
    by_state = collections.defaultdict(list)
    for rec in programs:
        by_state[rec["state"]].append(enrich(rec, collisions))
    assert len(by_state) == 52, f"expected 52 jurisdictions, got {len(by_state)}"
    out_dir = root / "site/data/state-funding"
    out_dir.mkdir(parents=True, exist_ok=True)
    written, state_summaries = {}, []
    for st in sorted(states_doc["records"], key=lambda s: s["usps"]):
        code, name, fips = st["usps"], st["name"], st["fips"]
        rows = sorted(by_state[code], key=lambda r: r["id"])
        doc = {
            "schema": SCHEMA, "platform": PLATFORM, "state": code,
            "state_name": name, "state_fips": fips,
            "as_of": source["as_of"], "honesty": HONESTY,
            "count": len(rows),
            "verification_counts": dict(collections.Counter(r["verification"] for r in rows)),
            "funding_type_counts": dict(collections.Counter(r["funding_type"] for r in rows)),
            "geography": {
                "counties": geo.get(code, {}).get("counties"),
                "places": geo.get(code, {}).get("places"),
                "subdivisions": geo.get(code, {}).get("subdivisions"),
                "source": "U.S. Census Bureau 2024 Gazetteer national registry",
                "note": "Township/city completeness counts; places' county assignment UNAVAILABLE in Gazetteer.",
            },
            "programs": rows,
        }
        path = out_dir / f"{code}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        written[f"{code}.json"] = path
        state_summaries.append({
            "state": code, "state_name": name, "state_fips": fips,
            "shard": f"{code}.json", "count": len(rows),
            "verification_counts": doc["verification_counts"],
            "funding_type_counts": doc["funding_type_counts"],
            "geography": doc["geography"],
        })
    totals = {
        "jurisdictions": 52,
        "programs": len(programs),
        "human_verified": sum(1 for r in programs if r["verification"] == "human_verified"),
        "listed": sum(1 for r in programs if r["verification"] == "listed"),
        "funding_type_counts": dict(collections.Counter(r["funding_type"] for r in programs)),
        "dated_deadlines": sum(1 for r in programs if r.get("deadline")),
        "deadline_unavailable": sum(1 for r in programs if not r.get("deadline")),
        "collisions_with_existing": len(collisions),
        "already_in_matrix": sum(1 for r in programs
                                 if any(x.get("layer", "").startswith("matrix:")
                                        for x in collisions.get(r["id"], []))),
        "geography": manifest_nat["totals"],
    }
    totals["net_new_matrix_records"] = totals["programs"] - totals["already_in_matrix"]
    index = {
        "schema": SCHEMA, "platform": PLATFORM, "as_of": source["as_of"],
        "honesty": HONESTY, "totals": totals, "states": state_summaries,
        "source": "data/registry/state-funding-source.json",
        "builder": "scripts/national/build_state_funding.py",
    }
    idx_path = out_dir / "index.json"
    idx_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    written["index.json"] = idx_path
    combined = {
        "schema": SCHEMA, "platform": PLATFORM, "as_of": source["as_of"],
        "honesty": HONESTY, "totals": totals,
        "programs": [enrich(r, collisions)
                     for r in sorted(programs, key=lambda r: (r["state"], r["id"]))],
    }
    mirror = root / "data/registry/state-funding.json"
    mirror.parent.mkdir(parents=True, exist_ok=True)
    mirror.write_text(json.dumps(combined, ensure_ascii=False, indent=1), encoding="utf-8")
    manifest = {
        "schema": SCHEMA, "as_of": source["as_of"], "totals": totals,
        "files": {rel: {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                        "bytes": p.stat().st_size}
                  for rel, p in sorted(written.items())},
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(totals, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
