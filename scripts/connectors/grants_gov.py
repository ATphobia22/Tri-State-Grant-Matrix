"""Grants.gov search2 connector (no auth, read-only).

POST https://api.grants.gov/v1/api/search2
Verified live 2026-12-25: returns {errorcode:0, data:{hitCount, oppHits:[...]}}.
search2 has no state filter; --state only labels jurisdiction_code on records
(it does not filter results) -- that limitation is stated in evidence Notes.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BaseAdapter, ConnectorError, http_post_json  # noqa: E402

API_URL = "https://api.grants.gov/v1/api/search2"
SOURCE_ID = "grants_gov"


class GrantsGovAdapter(BaseAdapter):
    def __init__(self, source_id: str = SOURCE_ID, jurisdiction_code: str = "US") -> None:
        super().__init__(
            source_id=source_id,
            source_url=API_URL,
            jurisdiction_code=jurisdiction_code,
            notes=(
                "Grants.gov search2 observed listings; search2 has no state filter, "
                "so jurisdiction_code is a label, not a filter. Not proof of "
                "eligibility -- confirm in the current NOFO on Grants.gov."
            ),
        )

    def fetch(self, params: Optional[dict] = None) -> Any:
        p = params or {}
        if p.get("state"):
            self.jurisdiction_code = str(p["state"]).upper()
        payload: dict[str, Any] = {
            "keyword": p.get("keyword", ""),
            "rows": int(p.get("rows", 25)),
            "startRecordNum": int(p.get("startRecordNum", 0)),
            "oppStatuses": p.get("oppStatuses", "posted|forecasted"),
        }
        for key in ("agencies", "eligibilities", "fundingCategories", "fundingInstruments", "cfda", "oppNum"):
            if p.get(key):
                payload[key] = p[key]
        raw = http_post_json(API_URL, payload)
        if not isinstance(raw, dict) or raw.get("errorcode") not in (0, "0", None):
            raise ConnectorError(f"Grants.gov search2 error: {json.dumps(raw)[:300]}")
        return raw

    def normalize(self, raw: Any) -> list[dict]:
        hits = ((raw or {}).get("data") or {}).get("oppHits")
        if hits is None:
            raise ConnectorError("Grants.gov response missing data.oppHits")
        records = []
        for hit in hits:
            opp_id = str(hit.get("id") or hit.get("number") or "").strip()
            if not opp_id or not hit.get("title"):
                continue  # skip malformed hit rather than fabricate fields
            records.append(
                self.make_record(
                    opportunity_id=f"grants-gov-{opp_id}",
                    title=str(hit["title"]).strip(),
                    agency=hit.get("agency") or hit.get("agencyCode"),
                    close_date=hit.get("closeDate"),
                    open_date=hit.get("openDate"),
                    status=hit.get("oppStatus"),
                    url=f"https://www.grants.gov/search-results-detail/{opp_id}",
                    extra={
                        k: hit[k]
                        for k in ("number", "agencyCode", "cfdaList", "docType")
                        if hit.get(k) not in (None, "", [])
                    },
                )
            )
        return records


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Grants.gov search2 snapshot connector (no auth)")
    ap.add_argument("--keyword", default="")
    ap.add_argument("--state", default="US", help="Jurisdiction label only; search2 has no state filter")
    ap.add_argument("--rows", type=int, default=25)
    ap.add_argument("--statuses", default="posted|forecasted", dest="oppStatuses")
    ap.add_argument("--out-dir", default=None, help="Write snapshot+evidence JSON here")
    args = ap.parse_args(argv)
    adapter = GrantsGovAdapter(jurisdiction_code=args.state.upper())
    try:
        records = adapter.run(
            {"keyword": args.keyword, "rows": args.rows, "state": args.state, "oppStatuses": args.oppStatuses},
            out_dir=args.out_dir,
        )
    except ConnectorError as exc:
        print(json.dumps({"source_id": SOURCE_ID, "error": str(exc)}), file=sys.stderr)
        return 1
    print(json.dumps({"source_id": SOURCE_ID, "count": len(records), "records": records}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
