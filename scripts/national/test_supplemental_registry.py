#!/usr/bin/env python3
"""Supplemental registry contract: dedupe, routing fields, honesty labels."""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
supp = json.loads((root/"site/data/national/sources/supplemental.json").read_text())
idx = json.loads((root/"site/data/national/sources/index.json").read_text())
entries = supp["entries"]; ids=[e["id"] for e in entries]; urls=[e["url"] for e in entries]
assert len(ids)==len(set(ids)), "duplicate supplemental ids"
assert len(urls)==len(set(urls)), "duplicate supplemental urls"
assert all(i.startswith("supp-") for i in ids)
assert idx["totals"]["supplemental_entries"]==len(entries)
assert idx["totals"]["all_registered_sources"]==728+34+len(entries)
for e in entries:
    assert e["verification_level"] in ("listed","connected"), e
    assert e["connector"] in ("manual_review","generic_rest"), e
    assert e["auth_type"]=="none" and e["env_key_name"] is None, e
    assert "eligibility" not in e and "deadline" not in e, e
print(f"supplemental registry OK: {len(entries)} entries")
