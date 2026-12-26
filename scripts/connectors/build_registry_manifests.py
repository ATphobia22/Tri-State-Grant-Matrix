#!/usr/bin/env python3
"""Build connector registry manifests from the live Grant Matrix source registry.

Reads the published source-registry shards (52 jurisdictions x 14 categories,
plus the federal shard) and generates connector manifests:

    data/registry/federal/<slug>.json   one file per federal source
    data/registry/states/<STATE>.json   one file per state, with a sources array
    data/registry/index.json            counts, dedupe report, provenance

Input is either the live registry (``--base-url``, default the Cloudflare
Pages sources directory) or a local copy of the shards (``--shards-dir``,
files named by state FIPS, e.g. ``13.json`` = GA, plus ``federal.json``).

Honesty rules baked into every manifest:

* A catalog listing or a successful API/search response is NOT proof of
  verified facilities, coverage, or eligibility. Eligibility, geography, and
  deadlines must be confirmed in the current NOFO / agency guidance.
* ``evidence_label`` mirrors the registry verification level only:
  ``connected`` -> ``OBSERVED`` (page opened/verified live in the registry),
  ``listed`` -> ``DERIVED`` (discovered and listed, not opened end-to-end),
  ``unavailable`` -> ``UNAVAILABLE`` (no source asserted; ``base_url`` null).
* ``env_key_name`` carries an environment-variable NAME only, never a value.
  Sources that need a key we do not have are marked ``not_connected``.
* Duplicate URLs are reported, not silently dropped: one agency legitimately
  serving two categories keeps both entries (distinct ``source_id``s).

Stdlib only; no third-party dependencies. Zero-dollar static/Actions friendly.
"""

from __future__ import annotations

import argparse
import collections
import datetime as _dt
import json
import re
import sys
import urllib.request
from pathlib import Path

DEFAULT_BASE_URL = "https://tri-state-grant-matrix.pages.dev/data/national/sources/"
SCHEMA_ID = "tristate.connector-registry.v1"

HONESTY = (
    "Catalog/API/search success is not proof of verified facilities, coverage, "
    "or eligibility. Confirm eligibility, geography, and deadlines in the "
    "current NOFO and agency guidance before relying on any source. "
    "evidence_label reflects registry verification only "
    "(connected=OBSERVED, listed=DERIVED, unavailable=UNAVAILABLE); "
    "missing sources stay UNAVAILABLE and are never invented."
)

CONNECTORS = (
    "grants_gov", "openfema", "usaspending", "census",
    "generic_rest", "generic_csv", "generic_rss", "manual_review",
)
FAST_CATEGORIES = {"grants_spoc", "emergency_management"}  # refresh daily
DEFAULT_REFRESH_HOURS = 168   # weekly
FAST_REFRESH_HOURS = 24       # grants_spoc / emergency_management

# Known no-auth (or key-gated) federal APIs, keyed by registry source_id.
# base_url is the connector endpoint; the registry page URL is preserved
# separately as registry_url so provenance is never lost. filename overrides
# the default slug so worked templates have stable, obvious names without
# duplicating or renaming the underlying source_id.
KNOWN_FEDERAL_CONNECTORS = {
    "us-fed-grants-gov-search": {
        "connector": "grants_gov",
        "filename": "grants_gov.json",
        "base_url": "https://api.grants.gov/v1/api/search2",
        "auth_type": "none",
        "env_key_name": None,
        "refresh_hours": 6,
        "target_tables": ["FundingOpportunity", "SourceEvidence"],
        "connection_status": "ready_no_auth",
        "connector_note": (
            "Grants.gov search2 API (no auth). Registry entry is the "
            "Grants.gov Search Grants hub page; connector endpoint is the "
            "search2 API. Search results are catalog data, not verified "
            "eligibility."
        ),
    },
    "us-fed-fema-grants-mitigation": {
        "connector": "openfema",
        "filename": "fema_openfema.json",
        "base_url": "https://www.fema.gov/api/open/v2/",
        "auth_type": "none",
        "env_key_name": None,
        "refresh_hours": 24,
        "target_tables": ["AwardRecord", "SourceEvidence"],
        "connection_status": "ready_no_auth",
        "connector_note": (
            "Registry entry is the FEMA hazard-mitigation grants hub "
            "(FMA/HMGP/BRIC); the machine-readable connector for the same "
            "source_id is the OpenFEMA API (no auth). One source, one "
            "manifest -- the hub page is kept as registry_url, not "
            "duplicated as a second source. OpenFEMA records describe "
            "past declarations/awards, not current eligibility."
        ),
    },
    "us-fed-usaspending": {
        "connector": "usaspending",
        "filename": "usaspending.json",
        "base_url": "https://api.usaspending.gov/api/v2/",
        "auth_type": "none",
        "env_key_name": None,
        "refresh_hours": 168,
        "target_tables": ["AwardRecord", "SourceEvidence"],
        "connection_status": "ready_no_auth",
        "connector_note": (
            "USASpending API (no auth). Award/spending history is research "
            "evidence about who was funded, not an application portal and "
            "not proof of eligibility for future awards."
        ),
    },
    "us-fed-census-acs-tiger": {
        "connector": "census",
        "filename": "census_tigerweb.json",
        "base_url": "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/",
        "auth_type": "none",
        "env_key_name": None,
        "refresh_hours": 168,
        "target_tables": ["JurisdictionReference", "SourceEvidence"],
        "connection_status": "ready_no_auth",
        "connector_note": (
            "Registry entry is Census data (ACS / TIGER / data.census.gov); "
            "connector endpoint is the Census TIGERweb REST service "
            "(no auth) for jurisdiction geography. Reference data only -- "
            "not a funding source and not eligibility evidence."
        ),
    },
    "us-fed-sam-gov-assistance-listings": {
        "connector": "generic_rest",
        "filename": "sam_gov.json",
        "base_url": "https://api.sam.gov/",
        "auth_type": "api_key",
        "env_key_name": "FED_SAM_GOV_API_KEY",  # NAME only, never a value
        "refresh_hours": 24,
        "target_tables": ["ProgramCatalog", "SourceEvidence"],
        "connection_status": "not_connected",
        "connector_note": (
            "SAM.gov API requires an API key. NOT CONNECTED: no key is "
            "configured; env_key_name names the variable to set "
            "(FED_SAM_GOV_API_KEY) and carries no secret value. Until a "
            "key is provided this source is manual_review in practice. "
            "Assistance Listings describe programs; live NOFOs and "
            "eligibility still come from Grants.gov / agency guidance."
        ),
    },
}

# Supplemental sources: verified real, but absent from the live registry.
# Encoded here so regeneration always keeps them, flagged supplemental:true.
# Additions require an official-source verification note and date.
SUPPLEMENTAL_SOURCES = [
    {
        "source_id": "us-ga-dbhdd-health-human-services",
        "jurisdiction_code": "GA",
        "jurisdiction_fips": "13",
        "category": "health_human_services",
        "name": "Georgia Department of Behavioral Health and Developmental Disabilities (DBHDD)",
        "base_url": "https://dbhdd.georgia.gov/",
        "registry_url": None,
        "auth_type": "none",
        "env_key_name": None,
        "refresh_hours": 168,
        "target_tables": ["SourceEvidence"],
        "connector": "manual_review",
        "verification_level": "listed",
        "evidence_label": "DERIVED",
        "connection_status": "manual_review",
        "supplemental": True,
        "official": True,
        "discovered_via": "official site search 2026-12-25 (dbhdd.georgia.gov)",
        "verified_live_date": "2026-12-25",
        "notes": (
            "Supplemental: DBHDD is verified real (Georgia Department of "
            "Behavioral Health and Developmental Disabilities, "
            "https://dbhdd.georgia.gov/, verified via official site search "
            "2026-12-25) but is NOT in the live registry, whose GA "
            "health_human_services entry is the Department of Public "
            "Health (DPH). Added because behavioral-health / developmental-"
            "disabilities funding routes through DBHDD, not DPH; flagged "
            "supplemental:true so it is never mistaken for a registry "
            "entry. Manual review only; listing is not proof of coverage "
            "or eligibility."
        ),
        "registry_notes": None,
    },
]


def _slug(source_id: str) -> str:
    """us-fed-hud-grants-cdbg -> hud_grants_cdbg.json"""
    stem = re.sub(r"^us-fed-", "", source_id)
    return re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_") + ".json"


def _generic_connector(url: str | None) -> str:
    """Only claim a generic machine connector on a clear URL signal."""
    if not url:
        return "manual_review"
    u = url.lower()
    if u.endswith((".rss", ".xml")) or "/feed" in u or "rss" in u.rsplit("/", 1)[-1]:
        return "generic_rss"
    if u.endswith(".csv") or ".csv?" in u:
        return "generic_csv"
    if "/api/" in u or u.rstrip("/").endswith("/api"):
        return "generic_rest"
    return "manual_review"


def _evidence_label(verification_level: str) -> str:
    return {
        "connected": "OBSERVED",
        "listed": "DERIVED",
        "unavailable": "UNAVAILABLE",
    }.get(verification_level, "UNAVAILABLE")


def entry_to_source(entry: dict) -> dict:
    """Map one registry entry to a connector-manifest source object."""
    source_id = entry["id"]
    category = entry["category"]
    verification = entry.get("verification_level") or "unavailable"
    registry_url = entry.get("url")
    known = KNOWN_FEDERAL_CONNECTORS.get(source_id)

    if verification == "unavailable" or not registry_url:
        # Never invent a source: no URL, no connector, UNAVAILABLE label.
        connector, base_url = "manual_review", None
        auth_type, env_key_name = "none", None
        connection_status = "unavailable"
        target_tables = ["SourceEvidence"]
        note = (
            "UNAVAILABLE in the live registry: no official source asserted "
            "for this jurisdiction/category. Kept as an explicit gap for "
            "manual review; do not substitute an unverified URL."
        )
    elif known:
        connector = known["connector"]
        base_url = known["base_url"]
        auth_type = known["auth_type"]
        env_key_name = known["env_key_name"]
        connection_status = known["connection_status"]
        target_tables = list(known["target_tables"])
        note = known["connector_note"]
    else:
        connector = _generic_connector(registry_url)
        base_url = registry_url
        auth_type, env_key_name = "none", None
        connection_status = "manual_review" if connector == "manual_review" else "ready_no_auth"
        target_tables = (
            ["FundingOpportunity", "SourceEvidence"]
            if category in FAST_CATEGORIES
            else ["SourceEvidence"]
        )
        note = (
            "No verified no-auth API known for this source; "
            + ("manual review of the official page."
               if connector == "manual_review"
               else f"generic {connector} connector inferred from URL shape only; verify before relying on it.")
            + " Listing is not proof of coverage or eligibility."
        )

    refresh = (
        known["refresh_hours"] if known and verification != "unavailable"
        else FAST_REFRESH_HOURS if category in FAST_CATEGORIES
        else DEFAULT_REFRESH_HOURS
    )

    return {
        "source_id": source_id,
        "jurisdiction_code": entry["state"],
        "jurisdiction_fips": entry["state_fips"],
        "category": category,
        "name": entry.get("name"),
        "base_url": base_url,
        "registry_url": registry_url,
        "auth_type": auth_type,
        "env_key_name": env_key_name,
        "refresh_hours": refresh,
        "target_tables": target_tables,
        "connector": connector,
        "verification_level": verification,
        "evidence_label": _evidence_label(verification),
        "connection_status": connection_status,
        "supplemental": False,
        "official": bool(entry.get("official")),
        "discovered_via": entry.get("discovered_via"),
        "verified_live_date": entry.get("verified_live_date"),
        "notes": note,
        "registry_notes": entry.get("notes"),
    }


def load_shards_local(shards_dir: Path) -> list[dict]:
    shards = []
    for path in sorted(shards_dir.glob("*.json")):
        with path.open(encoding="utf-8") as fh:
            shards.append(json.load(fh))
    if not shards:
        raise SystemExit(f"no shard JSON files found in {shards_dir}")
    return shards


def load_shards_remote(base_url: str) -> list[dict]:
    base = base_url.rstrip("/") + "/"

    def fetch(name: str) -> dict:
        req = urllib.request.Request(base + name, headers={"User-Agent": "grant-matrix-registry-builder"})
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 - fixed https registry
            return json.loads(resp.read().decode("utf-8"))

    manifest = fetch("manifest.json")
    names = sorted(manifest["shards"].keys())
    return [fetch(name) for name in names]


def build(shards: list[dict], out_dir: Path, provenance: str,
          generated_at: str | None = None) -> dict:
    """Generate all manifests under out_dir; return the index dict."""
    generated_at = generated_at or _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    as_of_values = sorted({s.get("as_of") for s in shards if s.get("as_of")})
    as_of = as_of_values[-1] if as_of_values else None

    federal_shards = [s for s in shards if s.get("state") == "US"]
    state_shards = sorted(
        (s for s in shards if s.get("state") != "US"),
        key=lambda s: s.get("state_fips", ""),
    )
    if len(federal_shards) != 1:
        raise SystemExit(f"expected exactly 1 federal shard, found {len(federal_shards)}")

    # --- federal: one file per source -------------------------------------
    federal_dir = out_dir / "federal"
    states_dir = out_dir / "states"
    federal_dir.mkdir(parents=True, exist_ok=True)
    states_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale generated files so regeneration cannot leave orphans.
    for stale in list(federal_dir.glob("*.json")) + list(states_dir.glob("*.json")):
        stale.unlink()

    federal_sources, federal_files = [], []
    for entry in federal_shards[0]["entries"]:
        source = entry_to_source(entry)
        known = KNOWN_FEDERAL_CONNECTORS.get(entry["id"], {})
        filename = known.get("filename") or _slug(entry["id"])
        manifest = {
            "schema": SCHEMA_ID,
            "manifest_type": "federal_source",
            "generated_at": generated_at,
            "as_of": as_of,
            "honesty": HONESTY,
            **source,
        }
        (federal_dir / filename).write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        federal_sources.append(source)
        federal_files.append(f"federal/{filename}")

    # --- states: one file per state ---------------------------------------
    supplemental_by_state: dict[str, list[dict]] = collections.defaultdict(list)
    for supp in SUPPLEMENTAL_SOURCES:
        supplemental_by_state[supp["jurisdiction_code"]].append(dict(supp))

    state_sources: list[dict] = []
    state_files = []
    registry_state_entries = 0
    for shard in state_shards:
        code = shard["state"]
        sources = [entry_to_source(e) for e in shard["entries"]]
        registry_state_entries += len(sources)
        # Supplemental entries join their state manifest, flagged, and are
        # never allowed to duplicate an existing source_id or URL.
        existing_ids = {s["source_id"] for s in sources}
        existing_urls = {s["base_url"] for s in sources if s["base_url"]}
        for supp in supplemental_by_state.get(code, []):
            if supp["source_id"] in existing_ids or supp["base_url"] in existing_urls:
                continue
            sources.append(supp)
        manifest = {
            "schema": SCHEMA_ID,
            "manifest_type": "state_sources",
            "jurisdiction_code": code,
            "jurisdiction_fips": shard["state_fips"],
            "generated_at": generated_at,
            "as_of": shard.get("as_of", as_of),
            "honesty": HONESTY,
            "counts": {
                "registry_entries": len(shard["entries"]),
                "supplemental": sum(1 for s in sources if s["supplemental"]),
                "sources": len(sources),
                "registered": sum(1 for s in sources if s["evidence_label"] != "UNAVAILABLE"),
                "unavailable": sum(1 for s in sources if s["evidence_label"] == "UNAVAILABLE"),
            },
            "sources": sources,
        }
        (states_dir / f"{code}.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        state_sources.extend(sources)
        state_files.append(f"states/{code}.json")

    all_sources = federal_sources + state_sources

    # --- dedupe report: report shared URLs, drop nothing ------------------
    id_counts = collections.Counter(s["source_id"] for s in all_sources)
    duplicate_ids = sorted(sid for sid, n in id_counts.items() if n > 1)
    by_url: dict[str, list[str]] = collections.defaultdict(list)
    for s in all_sources:
        if s["registry_url"]:
            by_url[s["registry_url"]].append(s["source_id"])
    shared_url_groups = [
        {
            "registry_url": url,
            "source_ids": sorted(ids),
            "disposition": (
                "kept: one official agency legitimately serves multiple "
                "categories; entries have distinct source_ids and are not "
                "duplicates"
            ),
        }
        for url, ids in sorted(by_url.items()) if len(ids) > 1
    ]

    def count_by(key: str, sources: list[dict]) -> dict:
        return dict(sorted(collections.Counter(s[key] for s in sources).items()))

    index = {
        "schema": SCHEMA_ID,
        "manifest_type": "registry_index",
        "generated_at": generated_at,
        "as_of": as_of,
        "honesty": HONESTY,
        "provenance": provenance,
        "counts": {
            "states": len(state_shards),
            "state_registry_entries": registry_state_entries,
            "state_registered": sum(
                1 for s in state_sources
                if not s["supplemental"] and s["evidence_label"] != "UNAVAILABLE"),
            "state_unavailable": sum(
                1 for s in state_sources if s["evidence_label"] == "UNAVAILABLE"),
            "supplemental_sources": sum(1 for s in all_sources if s["supplemental"]),
            "state_sources_total": len(state_sources),
            "federal_sources": len(federal_sources),
            "federal_registered": sum(
                1 for s in federal_sources if s["evidence_label"] != "UNAVAILABLE"),
            "federal_unavailable": sum(
                1 for s in federal_sources if s["evidence_label"] == "UNAVAILABLE"),
            "total_sources": len(all_sources),
        },
        "by_connector": count_by("connector", all_sources),
        "by_evidence_label": count_by("evidence_label", all_sources),
        "by_verification_level": count_by("verification_level", all_sources),
        "by_connection_status": count_by("connection_status", all_sources),
        "dedupe_report": {
            "duplicate_source_ids": duplicate_ids,
            "shared_url_groups": shared_url_groups,
            "duplicates_removed": 0,
            "note": (
                "No entries removed. Shared registry URLs are one agency "
                "serving multiple categories (distinct source_ids); "
                "supplemental sources are checked against existing "
                "source_ids and URLs before being added."
            ),
        },
        "supplemental_sources": [
            {"source_id": s["source_id"], "jurisdiction_code": s["jurisdiction_code"],
             "name": s["name"], "base_url": s["base_url"]}
            for s in all_sources if s["supplemental"]
        ],
        "files": {
            "federal": sorted(federal_files),
            "states": sorted(state_files),
        },
        "notes": (
            "target_tables are proposed logical targets for connector "
            "output (FundingOpportunity / AwardRecord / ProgramCatalog / "
            "JurisdictionReference / SourceEvidence), not a claim that any "
            "table is populated. env_key_name values are variable NAMES "
            "only; no secret values are stored in these manifests."
        ),
    }
    (out_dir / "index.json").write_text(
        json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return index


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL,
                        help="live registry sources directory (default: %(default)s)")
    parser.add_argument("--shards-dir", type=Path, default=None,
                        help="local directory of registry shards; overrides --base-url")
    parser.add_argument("--out", type=Path, default=Path("data/registry"),
                        help="output directory (default: %(default)s)")
    args = parser.parse_args(argv)

    if args.shards_dir:
        shards = load_shards_local(args.shards_dir)
        # Basename only: manifests are publishable, local paths are not.
        provenance = f"local copy of live registry shards (--shards-dir .../{args.shards_dir.name})"
    else:
        shards = load_shards_remote(args.base_url)
        provenance = f"live registry: {args.base_url}"

    index = build(shards, args.out, provenance)
    c = index["counts"]
    print(
        f"wrote {args.out}/index.json: {c['states']} states, "
        f"{c['state_registry_entries']} state registry entries "
        f"({c['state_registered']} registered, {c['state_unavailable']} UNAVAILABLE), "
        f"+{c['supplemental_sources']} supplemental, "
        f"{c['federal_sources']} federal sources, {c['total_sources']} total; "
        f"duplicate source_ids: {len(index['dedupe_report']['duplicate_source_ids'])}, "
        f"shared-URL groups: {len(index['dedupe_report']['shared_url_groups'])}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
