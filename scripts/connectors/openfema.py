"""OpenFEMA connector (no auth, read-only).

Dataset verified live 2026-12-25:
  GET https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries
(HazardMitigationAssistanceProjects returned HTTP 404 on v1 and v2 that day,
so it is NOT used.) Disaster declarations are observations that can signal
HMGP/PA/IA program availability for a designated area; they are not funding
opportunities and not eligibility determinations, and records say so.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BaseAdapter, ConnectorError, http_get_json  # noqa: E402

DATASET = "DisasterDeclarationsSummaries"
API_URL = f"https://www.fema.gov/api/open/v2/{DATASET}"
SOURCE_ID = "openfema"


class OpenFemaAdapter(BaseAdapter):
    def __init__(self, source_id: str = SOURCE_ID, jurisdiction_code: str = "US") -> None:
        super().__init__(
            source_id=source_id,
            source_url=API_URL,
            jurisdiction_code=jurisdiction_code,
            notes=(
                "OpenFEMA DisasterDeclarationsSummaries observations. A declaration "
                "may signal HMGP/PA/IA availability for the designated area; it is "
                "not a funding opportunity and not proof of eligibility. Confirm "
                "program status with FEMA / the state hazard mitigation officer."
            ),
        )

    def fetch(self, params: Optional[dict] = None) -> Any:
        p = params or {}
        query: dict[str, Any] = {
            "$top": int(p.get("rows", p.get("top", 25))),
            "$skip": int(p.get("skip", 0)),
            "$format": "json",
            "$orderby": p.get("orderby", "declarationDate desc"),
        }
        filters = []
        if p.get("state"):
            state = str(p["state"]).upper()
            self.jurisdiction_code = state
            filters.append(f"state eq '{state}'")
        if p.get("filter"):
            filters.append(str(p["filter"]))
        if filters:
            query["$filter"] = " and ".join(filters)
        url = f"{API_URL}?{urllib.parse.urlencode(query)}"
        self.source_url = url
        raw = http_get_json(url)
        if not isinstance(raw, dict) or DATASET not in raw:
            raise ConnectorError(f"OpenFEMA response missing {DATASET} key: {json.dumps(raw)[:300]}")
        return raw

    def normalize(self, raw: Any) -> list[dict]:
        rows = (raw or {}).get(DATASET)
        if rows is None:
            raise ConnectorError(f"OpenFEMA response missing {DATASET}")
        records = []
        for row in rows:
            decl = row.get("femaDeclarationString") or row.get("id")
            if not decl:
                continue
            programs = [
                name
                for name, flag in (
                    ("HMGP", "hmProgramDeclared"),
                    ("PA", "paProgramDeclared"),
                    ("IA", "iaProgramDeclared"),
                    ("IH", "ihProgramDeclared"),
                )
                if row.get(flag)
            ]
            title_bits = [str(decl), str(row.get("declarationTitle") or row.get("incidentType") or "Disaster declaration")]
            if row.get("designatedArea"):
                title_bits.append(str(row["designatedArea"]))
            records.append(
                self.make_record(
                    opportunity_id=f"openfema-{decl}-{row.get('placeCode') or row.get('id')}",
                    title=" — ".join(title_bits),
                    agency="Federal Emergency Management Agency (FEMA)",
                    # No application close date exists in this dataset; leave
                    # unavailable rather than inventing one. Declaration date
                    # is the observation date (open_date).
                    close_date=None,
                    open_date=row.get("declarationDate"),
                    status="declared",
                    url="https://www.fema.gov/disaster/declarations",
                    jurisdiction_code=str(row.get("state") or self.jurisdiction_code),
                    extra={
                        "record_type": "observation",
                        "programs_declared": programs,
                        **{
                            k: row[k]
                            for k in (
                                "disasterNumber", "declarationType", "incidentType",
                                "designatedArea", "fipsStateCode", "fipsCountyCode",
                                "incidentBeginDate", "incidentEndDate", "lastRefresh",
                            )
                            if row.get(k) not in (None, "")
                        },
                    },
                )
            )
        return records


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="OpenFEMA DisasterDeclarationsSummaries connector (no auth)")
    ap.add_argument("--state", default=None, help="Two-letter state filter, e.g. IN")
    ap.add_argument("--rows", type=int, default=25)
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args(argv)
    adapter = OpenFemaAdapter(jurisdiction_code=(args.state or "US").upper())
    try:
        records = adapter.run({"state": args.state, "rows": args.rows}, out_dir=args.out_dir)
    except ConnectorError as exc:
        print(json.dumps({"source_id": SOURCE_ID, "error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps({"source_id": SOURCE_ID, "count": len(records), "records": records}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
