#!/usr/bin/env python3
"""Build the United States Grant Matrix module data layer.

Anthony directive 2026-12-25: the nine-county catalog becomes the
United States Grant Matrix module inside i-CARE GODFirst Edition —
all states in it.

Layers (provenance-labeled, deduped, no invented facts):
  1. federal_opportunities — Grants.gov discovery snapshot hits,
     normalized + status computed from the published close date.
  2. federal_pathways — 34 federal lighthouse registry entries.
  3. state_pathways — per-state lighthouse registry entries by
     category, with refresh cadence + computed next-check date.
     Pathways are doors to check, never invented deadlines/amounts.
  4. curated_programs — the 101-program catalog retained as the
     verified-depth subset (FED + IN/IL/KY), tagged by scope.
  5. state_programs — state funding programs researched 2026-12-26
     (site/data/state-funding/<XX>.json; 367 across 52 jurisdictions,
     294 human_verified / 73 listed; records already present as
     curated/pathway rows are cross-referenced, not duplicated).
     Funding type is labeled grant vs revolving loan (SRF); missing
     deadline stays UNAVAILABLE with the published cadence.
  6. connector_opportunities — optional site/data/connectors/*.json
     snapshots (Grants.gov/OpenFEMA) when the 6h refresh has
     committed them; absent snapshots are reported, not faked.

Inputs (repo-relative): site/data/catalog.json,
site/data/discovery.json, site/data/national/states.json,
site/data/national/sources/{index,federal,<fips>}.json,
site/data/connectors/*.json (optional).
Outputs: site/data/us-grant-matrix/{index,federal,manifest}.json
and site/data/us-grant-matrix/states/<FIPS>.json (52 shards).

Honesty: listed/connected is not verified facilities, coverage, or
eligibility. Eligibility shown is examples only — verify in NOFO.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

SCHEMA = "icare.us-grant-matrix.v1"
MODULE = "United States Grant Matrix"
PLATFORM = "i-CARE GODFirst Edition"
HONESTY = (
    "Listed/connected only — not proof of verified facilities, coverage, "
    "or government-program eligibility. Eligibility shown is examples; "
    "verify eligibility, geography, deadlines, and amounts in the current "
    "NOFO / agency guidance. Pathway records carry no deadline or amount "
    "unless an official source published one in the curated catalog."
)

CATEGORY_LABELS = {
    "grants_spoc": "State grant portal / SPOC",
    "emergency_management": "Emergency management / FEMA",
    "housing_community": "Housing & community development (CDBG)",
    "transportation": "Transportation (DOT)",
    "environment_water": "Environment & water (SRF)",
    "agriculture": "Agriculture",
    "education": "Education",
    "health_human_services": "Health & human services",
    "economic_development": "Economic development",
    "library_archives": "Library & archives",
    "energy": "Energy",
    "broadband": "Broadband",
    "governor_legislature": "Governor & legislature",
    "open_data": "Open data",
}
CADENCE_DAYS = {
    "grants_spoc": 7, "emergency_management": 7,
    "housing_community": 14, "transportation": 14,
    "environment_water": 14, "health_human_services": 14,
    "economic_development": 14, "energy": 14, "broadband": 14,
    "agriculture": 30, "education": 30, "library_archives": 30,
    "governor_legislature": 30, "open_data": 30,
}
ELIGIBILITY_EXAMPLES = {
    "grants_spoc": "Varies by program — state, local, tribal, nonprofit examples; verify in NOFO",
    "emergency_management": "State/tribe/territory applicants, locals often subapplicants — verify in NOFO",
    "housing_community": "Entitlement/non-entitlement local governments examples — verify in NOFO",
    "transportation": "State DOT / local public agency examples — verify in NOFO",
    "environment_water": "Public water systems / local government examples — verify in NOFO",
    "agriculture": "Producer, rural community, nonprofit examples — verify in NOFO",
    "education": "School district / institution examples — verify in NOFO",
    "health_human_services": "Public health / nonprofit / local government examples — verify in NOFO",
    "economic_development": "Local government / development district examples — verify in NOFO",
    "library_archives": "Library / archives / historical society examples — verify in NOFO",
    "energy": "State energy office / local government examples — verify in NOFO",
    "broadband": "State broadband office / provider / local examples — verify in NOFO",
    "governor_legislature": "Appropriations routing — verify in official guidance",
    "open_data": "Data resource, not a funding program",
}


def load(path: Path, required: bool = True):
    if not path.exists():
        if required:
            raise SystemExit(f"missing required input: {path}")
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def parse_close(raw):
    if not raw:
        return None
    raw = str(raw).strip()
    for fmt in ("%m/%d/%Y", "%Y-%m-%d"):
        try:
            from datetime import datetime
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def status_for(close: date | None, as_of: date) -> str:
    if close is None:
        return "verify"
    if close < as_of:
        return "closed"
    if (close - as_of).days <= 30:
        return "closing_soon"
    return "open"


def pathway_record(entry: dict, as_of: date) -> dict:
    cat = entry.get("category", "")
    cadence = CADENCE_DAYS.get(cat, 30)
    level = entry.get("verification_level") or "listed"
    return {
        "id": entry["id"],
        "layer": "state_pathway" if entry.get("state") != "US" else "federal_pathway",
        "title": entry.get("name"),
        "agency": entry.get("name"),
        "state": entry.get("state"),
        "state_fips": entry.get("state_fips"),
        "category": cat,
        "category_label": CATEGORY_LABELS.get(cat, cat),
        "source_url": entry.get("url"),
        "domain": entry.get("domain"),
        "official": bool(entry.get("official")),
        "verification_level": level,
        "evidence_label": "UNAVAILABLE" if level == "unavailable" else "OBSERVED",
        "eligibility_examples": ELIGIBILITY_EXAMPLES.get(cat, "Verify in NOFO"),
        "close_date": None,
        "status": "unavailable" if level == "unavailable" else "pathway",
        "refresh_cadence_days": cadence,
        "next_check": (as_of + timedelta(days=cadence)).isoformat(),
        "last_checked": entry.get("verified_live_date") or as_of.isoformat(),
        "discovered_via": entry.get("discovered_via"),
        "notes": entry.get("notes"),
        "eligibility_verified": False,
    }


def curated_record(p: dict, catalog_as_of: str, as_of: date) -> dict:
    close = parse_close(p.get("deadline"))
    return {
        "id": p["id"],
        "layer": "curated_program",
        "title": p.get("name"),
        "agency": p.get("sector"),
        "state": p.get("scope"),
        "category": p.get("sector"),
        "category_label": p.get("sector"),
        "source_url": p.get("official"),
        "documents_url": p.get("documents"),
        "deadline_source": p.get("deadline_source"),
        "official": True,
        "verification_level": "connected" if p.get("reviewed") else "listed",
        "evidence_label": "OBSERVED",
        "eligibility_examples": p.get("applicants") or "Verify in NOFO",
        "applicant_types": p.get("applicant_types"),
        "applicant_notes": p.get("applicant_notes"),
        "close_date": close.isoformat() if close else None,
        "status": status_for(close, as_of) if close else "pathway",
        "status_text": p.get("status"),
        "funding_type": p.get("funding_type"),
        "last_checked": p.get("reviewed") or catalog_as_of,
        "notes": p.get("notes"),
        "eligibility_verified": False,
        "depth": "verified-depth subset (Tri-State home region + federal)",
    }


def discovery_records(discovery: dict, as_of: date) -> list[dict]:
    seen, out = {}, []
    for topic, block in sorted((discovery or {}).items()):
        checked = (block or {}).get("checked", "")
        for hit in (block or {}).get("hits", []):
            hid = str(hit.get("id") or "")
            if not hid or hid in seen:
                if hid in seen and topic not in seen[hid]["topics"]:
                    seen[hid]["topics"].append(topic)
                continue
            close = parse_close(hit.get("closeDate"))
            rec = {
                "id": f"grantsgov:{hid}",
                "layer": "federal_opportunity",
                "title": hit.get("title"),
                "agency": hit.get("agency"),
                "state": "US",
                "category": topic,
                "category_label": topic.title(),
                "topics": [topic],
                "source_url": f"https://www.grants.gov/search-results-detail/{hid}",
                "official": True,
                "verification_level": "connected",
                "evidence_label": "OBSERVED",
                "eligibility_examples": "See NOFO on Grants.gov — verify eligibility there",
                "close_date": close.isoformat() if close else None,
                "status": status_for(close, as_of),
                "last_checked": checked[:10] or as_of.isoformat(),
                "discovered_via": "Grants.gov discovery snapshot (keyword search)",
                "eligibility_verified": False,
            }
            seen[hid] = rec
            out.append(rec)
    out.sort(key=lambda r: (r["close_date"] or "9999-12-31", r["title"] or ""))
    return out


def connector_records(conn_dir: Path, as_of: date) -> tuple[list[dict], list[str]]:
    out, used = [], []
    if not conn_dir.is_dir():
        return out, used
    for path in sorted(conn_dir.glob("*.json")):
        if path.name.endswith(".evidence.json"):
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        items = data.get("records") or data.get("items") or data.get("opportunities") or []
        if not isinstance(items, list):
            continue
        used.append(path.name)
        for it in items:
            if not isinstance(it, dict) or not (it.get("title") or it.get("name")):
                continue
            close = parse_close(it.get("close_date") or it.get("closeDate"))
            out.append({
                "id": f"connector:{path.stem}:{it.get('id') or it.get('title')}",
                "layer": "connector_opportunity",
                "title": it.get("title") or it.get("name"),
                "agency": it.get("agency"),
                "state": it.get("state") or "US",
                "category": it.get("category") or path.stem,
                "category_label": it.get("category") or path.stem,
                "source_url": it.get("source_url") or it.get("url"),
                "official": True,
                "verification_level": "connected",
                "evidence_label": "OBSERVED",
                "eligibility_examples": it.get("eligibility") or "Verify in NOFO",
                "close_date": close.isoformat() if close else None,
                "status": status_for(close, as_of) if close else "pathway",
                "last_checked": str(data.get("retrieved_at") or data.get("as_of") or as_of)[:10],
                "discovered_via": f"connector snapshot {path.name}",
                "eligibility_verified": False,
            })
    return out, used


GROUP_LABELS = {
    "water_srf": "Water / wastewater SRF",
    "water_quality_grant": "Water quality grant",
    "broadband": "Broadband",
    "housing_cdbg": "Housing / CDBG",
    "hazard_mitigation": "Hazard mitigation / resilience",
    "agriculture": "Agriculture",
    "health": "Health",
    "historic_preservation": "Historic preservation",
    "energy": "Energy",
    "rural_community": "Rural / community development",
    "other": "State funding",
}


def state_program_record(r: dict, fips: str, as_of: date) -> dict:
    close = parse_close(r.get("deadline"))
    eligible = r.get("eligible_applicants") or []
    return {
        "id": r["id"],
        "layer": "state_program",
        "title": r.get("program"),
        "agency": r.get("agency"),
        "state": r.get("state"),
        "state_fips": fips,
        "category": r.get("category_group"),
        "category_label": GROUP_LABELS.get(r.get("category_group"),
                                           r.get("category_group")),
        "source_url": r.get("url"),
        "official": True,
        "verification_level": r.get("verification"),
        "evidence_label": "OBSERVED" if r.get("verification") == "human_verified" else "LISTED",
        "eligibility_examples": (", ".join(eligible)
                                 if eligible and eligible != ["UNAVAILABLE"]
                                 else "UNAVAILABLE — verify in official notice"),
        "eligible_applicants": eligible,
        "close_date": close.isoformat() if close else None,
        "deadline_label": r.get("deadline_label") or "UNAVAILABLE",
        "cadence": r.get("cadence"),
        "status": status_for(close, as_of) if close else "program",
        "funding_type": r.get("funding_type"),
        "funding_label": r.get("funding_label"),
        "amount": r.get("amount"),
        "last_checked": "2026-12-26",
        "discovered_via": "State funding depth research 2026-12-26 (data/registry/state-funding-source.json)",
        "notes": r.get("evidence_note"),
        "eligibility_verified": False,
        "existing_refs": r.get("existing_refs") or [],
    }


def dedupe(records: list[dict]) -> tuple[list[dict], int]:
    seen, out, dropped = set(), [], 0
    for r in records:
        key = r["id"]
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        out.append(r)
    return out, dropped


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".", help="repo root")
    ap.add_argument("--as-of", default=None, help="YYYY-MM-DD (default: sources index as_of)")
    args = ap.parse_args()
    root = Path(args.root)
    site = root / "site" / "data"

    catalog = load(site / "catalog.json")
    discovery = load(site / "discovery.json", required=False) or {}
    states_doc = load(site / "national" / "states.json")
    sources_index = load(site / "national" / "sources" / "index.json")
    federal_doc = load(site / "national" / "sources" / "federal.json")

    as_of = date.fromisoformat(args.as_of or sources_index.get("as_of") or "2026-12-25")
    catalog_as_of = catalog.get("as_of", "")
    states = states_doc["records"]
    assert len(states) == 52, f"expected 52 states/DC/PR, got {len(states)}"

    fed_opps = discovery_records(discovery, as_of)
    conn_opps, conn_files = connector_records(site / "connectors", as_of)
    # connector records that duplicate a discovery id by title+close drop out
    fed_keys = {(r["title"], r["close_date"]) for r in fed_opps}
    conn_opps = [r for r in conn_opps if (r["title"], r["close_date"]) not in fed_keys]
    fed_pathways = [pathway_record(e, as_of) for e in federal_doc["entries"]]
    curated = [curated_record(p, catalog_as_of, as_of) for p in catalog["programs"]]
    curated_fed = [r for r in curated if r["state"] == "FED"]

    out_dir = site / "us-grant-matrix"
    (out_dir / "states").mkdir(parents=True, exist_ok=True)

    federal_records, dup_fed = dedupe(fed_opps + conn_opps + fed_pathways + curated_fed)
    federal_doc_out = {
        "schema": SCHEMA, "module": MODULE, "platform": PLATFORM,
        "scope": "US", "as_of": as_of.isoformat(), "honesty": HONESTY,
        "counts": {
            "federal_opportunities": len(fed_opps),
            "connector_opportunities": len(conn_opps),
            "federal_pathways": len(fed_pathways),
            "curated_federal_programs": len(curated_fed),
            "total": len(federal_records),
        },
        "connector_snapshots_used": conn_files,
        "records": federal_records,
    }

    state_summaries, total_pathways, total_unavailable = [], 0, 0
    written = {}
    for st in states:
        fips, code, name = st["fips"], st["usps"], st["name"]
        shard = load(site / "national" / "sources" / f"{fips}.json")
        pathways = [pathway_record(e, as_of) for e in shard["entries"]]
        total_pathways += len(pathways)
        total_unavailable += sum(1 for r in pathways if r["status"] == "unavailable")
        state_curated = [r for r in curated if r["state"] == code]
        sf_doc = load(site / "state-funding" / f"{code}.json", required=False) or {}
        state_programs = [state_program_record(r, fips, as_of)
                          for r in sf_doc.get("programs", [])
                          if not r.get("already_in_matrix")]
        records, _ = dedupe(pathways + state_curated + state_programs)
        doc = {
            "schema": SCHEMA, "module": MODULE, "platform": PLATFORM,
            "state": code, "state_name": name, "state_fips": fips,
            "as_of": as_of.isoformat(), "honesty": HONESTY,
            "counts": {
                "state_pathways": len(pathways),
                "registered_pathways": sum(1 for r in pathways if r["status"] != "unavailable"),
                "unavailable_pathways": sum(1 for r in pathways if r["status"] == "unavailable"),
                "curated_programs": len(state_curated),
                "state_programs": len(state_programs),
                "federal_opportunities_available": len(fed_opps) + len(conn_opps),
                "federal_pathways_available": len(fed_pathways),
                "total_records": len(records),
            },
            "geography": {
                "counties_shard": f"data/national/{fips}/counties.json",
                "places_shard": f"data/national/{fips}/places.json",
                "subdivisions_shard": f"data/national/{fips}/subdivisions.json",
                "dashboard": f"dashboard.html#{code}",
                "note": "County/township/city geography loads per state from Census Gazetteer shards (DERIVED hierarchy).",
            },
            "state_funding_shard": f"data/state-funding/{code}.json",
            "records": records,
        }
        path = out_dir / "states" / f"{fips}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        written[f"states/{fips}.json"] = path
        state_summaries.append({
            "state": code, "state_name": name, "state_fips": fips,
            "shard": f"states/{fips}.json",
            **doc["counts"],
        })

    fed_path = out_dir / "federal.json"
    fed_path.write_text(json.dumps(federal_doc_out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    written["federal.json"] = fed_path

    index = {
        "schema": SCHEMA, "module": MODULE, "platform": PLATFORM,
        "as_of": as_of.isoformat(), "catalog_as_of": catalog_as_of,
        "honesty": HONESTY,
        "categories": [{"id": k, "label": v, "refresh_cadence_days": CADENCE_DAYS[k]}
                       for k, v in CATEGORY_LABELS.items()],
        "totals": {
            "states": 52,
            "state_pathways": total_pathways,
            "unavailable_pathways": total_unavailable,
            "federal_pathways": len(fed_pathways),
            "federal_opportunities": len(fed_opps),
            "connector_opportunities": len(conn_opps),
            "curated_programs": len(curated),
            "curated_federal": len(curated_fed),
            "duplicates_dropped": dup_fed,
            "state_programs": sum(s["state_programs"] for s in state_summaries),
            "state_programs_researched": 367,
            "state_programs_already_in_matrix": 5,
            "records_total": total_pathways + len(federal_records)
                             + sum(s["curated_programs"] for s in state_summaries)
                             + sum(s["state_programs"] for s in state_summaries),
        },
        "layers": {
            "federal_opportunity": "Grants.gov discovery snapshot, status computed from published close date",
            "connector_opportunity": "6h connector snapshots when committed; absent = reported, not faked",
            "federal_pathway": "Federal lighthouse registry doors by category",
            "state_pathway": "State lighthouse registry doors by category, cadence + next-check, no invented deadlines",
            "curated_program": "101-program verified-depth subset (FED + IN/IL/KY nine counties) integrated by scope tag",
            "state_program": "State funding programs researched 2026-12-26 (367 across 52 jurisdictions, 294 human_verified / 73 listed; 5 already present as curated/pathway records and not duplicated). Funding type labeled grant vs revolving loan; deadline UNAVAILABLE + cadence where unpublished.",
        },
        "connector_snapshots_used": conn_files,
        "state_funding": {"dataset": "data/state-funding/index.json", "programs": 367,
                          "human_verified": 294, "listed": 73,
                          "net_new_matrix_records": sum(s["state_programs"] for s in state_summaries)},
        "states": state_summaries,
        "worker_routes": {
            "overview": "/v1/usa/{state}/overview",
            "opportunities": "/v1/usa/{state}/opportunities",
            "sources": "/v1/usa/{state}/sources",
            "note": "Live Worker aggregation with snapshot fallback in UI; eligibility_verified always false.",
        },
    }
    idx_path = out_dir / "index.json"
    idx_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    written["index.json"] = idx_path

    manifest = {
        "schema": SCHEMA, "module": MODULE, "as_of": as_of.isoformat(),
        "files": {rel: {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
                        "bytes": p.stat().st_size}
                  for rel, p in sorted(written.items())},
        "totals": index["totals"],
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    print(json.dumps(index["totals"], indent=1))
    print(f"wrote {len(written) + 1} files under {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
