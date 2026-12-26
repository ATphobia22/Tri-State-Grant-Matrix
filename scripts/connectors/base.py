"""Shared base for Grant Matrix snapshot connectors.

Stdlib only. Connectors run in GitHub Actions (snapshot refresh), are
read-only, rate-respecting, and label every record OBSERVED with
eligibility_verified=False: observing a listing is never proof that any
applicant is eligible. Confirm eligibility/deadlines in the current
NOFO / agency guidance.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

USER_AGENT = "GrantMatrixConnector/1.0 (+https://tri-state-grant-matrix.pages.dev/; snapshot refresh; read-only)"
DEFAULT_TIMEOUT = 30
EVIDENCE_LABEL = "OBSERVED"
HONESTY_NOTE = (
    "Observed listing only; not proof of eligibility, coverage, or a current "
    "deadline. Confirm in the current NOFO and agency guidance."
)


class ConnectorError(RuntimeError):
    """Honest connector failure (network, HTTP, or malformed payload)."""


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_date(value: Any) -> Optional[str]:
    """Normalize common date strings to YYYY-MM-DD; None if unparseable/absent.

    Never invents a date: unknown input stays None (unavailable).
    """
    if value in (None, "", "null"):
        return None
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(text[:10], fmt).date().isoformat()
        except ValueError:
            pass
    # ISO timestamps, e.g. 2026-12-02T00:00:00.000Z
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return None


def http_request(
    url: str,
    *,
    method: str = "GET",
    json_body: Optional[dict] = None,
    headers: Optional[dict] = None,
    timeout: int = DEFAULT_TIMEOUT,
    retries: int = 1,
) -> bytes:
    """One request, retrying once on transient failure. Raises ConnectorError.

    Rate-respecting: honors Retry-After (capped at 5s), otherwise waits 1s
    before the single retry. No retry on other 4xx (client error is final).
    """
    data = json.dumps(json_body).encode("utf-8") if json_body is not None else None
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json, text/csv, application/rss+xml, application/atom+xml, */*"}
    if data is not None:
        hdrs["Content-Type"] = "application/json"
    if headers:
        hdrs.update(headers)
    last_error: Optional[Exception] = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            body = ""
            try:
                body = exc.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            last_error = ConnectorError(f"HTTP {exc.code} from {url}: {exc.reason} {body}".strip())
            if exc.code not in (429, 500, 502, 503, 504) or attempt >= retries:
                raise last_error from exc
            wait = min(float(exc.headers.get("Retry-After") or 1), 5.0) if exc.headers else 1.0
            time.sleep(max(wait, 0.0))
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_error = ConnectorError(f"Request to {url} failed: {exc}")
            if attempt >= retries:
                raise last_error from exc
            time.sleep(1.0)
    raise last_error or ConnectorError(f"Request to {url} failed")  # pragma: no cover


def http_get_json(url: str, **kw: Any) -> Any:
    raw = http_request(url, **kw)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ConnectorError(f"Non-JSON response from {url}: {exc}") from exc


def http_post_json(url: str, payload: dict, **kw: Any) -> Any:
    raw = http_request(url, method="POST", json_body=payload, **kw)
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ConnectorError(f"Non-JSON response from {url}: {exc}") from exc


@dataclass
class FundingOpportunity:
    opportunity_id: str
    title: str
    agency: Optional[str] = None
    close_date: Optional[str] = None  # YYYY-MM-DD or None (unavailable, never invented)
    url: Optional[str] = None
    jurisdiction_code: str = "US"
    source_id: str = ""
    evidence_label: str = EVIDENCE_LABEL
    eligibility_verified: bool = False
    open_date: Optional[str] = None
    status: Optional[str] = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        d = asdict(self)
        if not d["extra"]:
            d.pop("extra")
        return d


@dataclass
class SourceEvidence:
    source_id: str
    SourceURL: str
    VerifiedAt: str  # ISO-8601 UTC
    Notes: str
    evidence_label: str = EVIDENCE_LABEL
    eligibility_verified: bool = False
    opportunity_id: Optional[str] = None
    record_count: Optional[int] = None

    def to_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items() if v is not None}


def _safe_name(source_id: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]+", "-", source_id).strip("-.")
    if not name:
        raise ConnectorError(f"Unsafe/empty source_id: {source_id!r}")
    return name


class BaseAdapter(ABC):
    """fetch(params)->raw ; normalize(raw)->list[FundingOpportunity dict]."""

    def __init__(
        self,
        source_id: str,
        source_url: str,
        jurisdiction_code: str = "US",
        notes: str = "",
    ) -> None:
        self.source_id = source_id
        self.source_url = source_url
        self.jurisdiction_code = jurisdiction_code or "US"
        self.notes = notes or HONESTY_NOTE

    @abstractmethod
    def fetch(self, params: Optional[dict] = None) -> Any:
        """Fetch raw payload from the source (read-only, no auth by default)."""

    @abstractmethod
    def normalize(self, raw: Any) -> list[dict]:
        """Normalize raw payload to FundingOpportunity dicts."""

    def make_record(self, **kw: Any) -> dict:
        kw.setdefault("jurisdiction_code", self.jurisdiction_code)
        kw.setdefault("source_id", self.source_id)
        kw["evidence_label"] = EVIDENCE_LABEL
        kw["eligibility_verified"] = False
        if "close_date" in kw:
            kw["close_date"] = parse_date(kw["close_date"])
        if "open_date" in kw:
            kw["open_date"] = parse_date(kw["open_date"])
        return FundingOpportunity(**kw).to_dict()

    def write_evidence(self, records: list[dict], out_dir: str | Path) -> list[SourceEvidence]:
        """Write <source_id>.json snapshot + <source_id>.evidence.json.

        Returns one SourceEvidence per record (plus the snapshot header in
        both files carries SourceURL / VerifiedAt / Notes / OBSERVED /
        eligibility_verified=false).
        """
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        verified_at = utc_now_iso()
        header = SourceEvidence(
            source_id=self.source_id,
            SourceURL=self.source_url,
            VerifiedAt=verified_at,
            Notes=self.notes,
            record_count=len(records),
        )
        evidence = [
            SourceEvidence(
                source_id=self.source_id,
                SourceURL=(r.get("url") or self.source_url),
                VerifiedAt=verified_at,
                Notes=self.notes,
                opportunity_id=r.get("opportunity_id"),
            )
            for r in records
        ]
        snapshot = {
            "schema": "tristate.connector-snapshot.v1",
            **header.to_dict(),
            "records": records,
        }
        name = _safe_name(self.source_id)
        (out / f"{name}.json").write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
        (out / f"{name}.evidence.json").write_text(
            json.dumps({**header.to_dict(), "evidence": [e.to_dict() for e in evidence]}, indent=2) + "\n",
            encoding="utf-8",
        )
        return evidence

    def run(self, params: Optional[dict] = None, out_dir: Optional[str | Path] = None) -> list[dict]:
        records = self.normalize(self.fetch(params or {}))
        if out_dir is not None:
            self.write_evidence(records, out_dir)
        return records
