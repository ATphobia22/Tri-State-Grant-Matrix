"""Generic fallback adapters driven by a manifest config dict (no auth).

Config example:
  {
    "source_id": "us-in-example",
    "connector_type": "generic_rss",          # generic_rest|generic_csv|generic_rss
    "feed_url": "https://example.gov/grants/feed.xml",
    "jurisdiction_code": "IN",
    "agency": "Example Agency",               # optional default
    "list_path": "data.items",                # generic_rest only
    "field_map": {"title": "name", "close_date": "due", "url": "link",
                  "opportunity_id": "id", "agency": "org"},
    "auth": "none"                            # anything else -> not connected
  }
Field-map values may be dotted paths for nested JSON. Records stay OBSERVED /
eligibility_verified=false; a feed listing is not an eligibility finding.
"""
from __future__ import annotations

import csv
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from base import BaseAdapter, ConnectorError, http_request, parse_date  # noqa: E402

DEFAULT_FIELD_MAP = {
    "opportunity_id": ("id", "opportunity_id", "guid", "number", "slug"),
    "title": ("title", "name", "opportunity_title", "headline"),
    "agency": ("agency", "organization", "org", "publisher", "source"),
    "close_date": ("close_date", "closeDate", "deadline", "due_date", "due", "closing_date"),
    "open_date": ("open_date", "openDate", "posted_date", "pubDate", "published", "updated", "date"),
    "url": ("url", "link", "href", "permalink"),
    "status": ("status", "oppStatus", "state"),
    "jurisdiction_code": ("jurisdiction_code", "state_code", "state"),
}


def _dig(obj: Any, dotted: str) -> Any:
    cur = obj
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, list) and part.isdigit() and int(part) < len(cur):
            cur = cur[int(part)]
        else:
            return None
    return cur


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80] or "record"


class GenericAdapter(BaseAdapter):
    """One adapter, three wire formats: rest (JSON list), csv, rss/atom."""

    def __init__(self, config: dict) -> None:
        if not isinstance(config, dict):
            raise ConnectorError("Generic connector config must be a dict")
        auth = str(config.get("auth") or config.get("auth_type") or "none").lower()
        if auth not in ("none", "no_auth", "public", ""):
            raise ConnectorError(
                f"Generic connector {config.get('source_id')!r} requires auth={auth!r}; "
                "not connected (no credentials are read by snapshot connectors)"
            )
        self.config = config
        self.feed_url = config.get("feed_url") or config.get("url")
        if not self.feed_url:
            raise ConnectorError(f"Generic connector {config.get('source_id')!r} has no feed_url")
        ctype = str(config.get("connector_type") or config.get("type") or "generic_rest").lower()
        self.format = (
            "csv" if "csv" in ctype else "rss" if ("rss" in ctype or "atom" in ctype or "feed" in ctype) else "rest"
        )
        if config.get("format"):
            self.format = str(config["format"]).lower()
        super().__init__(
            source_id=str(config.get("source_id") or config.get("id") or "generic"),
            source_url=str(self.feed_url),
            jurisdiction_code=str(config.get("jurisdiction_code") or config.get("state") or "US"),
            notes=config.get("notes")
            or "Generic feed observation; listed only, not proof of eligibility or a current deadline.",
        )

    # -- fetch -------------------------------------------------------------
    def fetch(self, params: Optional[dict] = None) -> Any:
        raw = http_request(str(self.feed_url))
        text = raw.decode("utf-8", "replace")
        if self.format == "rest":
            try:
                return json.loads(text)
            except json.JSONDecodeError as exc:
                raise ConnectorError(f"Generic REST feed {self.feed_url} is not JSON: {exc}") from exc
        return text  # csv / rss parsed in normalize (also unit-testable offline)

    # -- normalize ---------------------------------------------------------
    def _record_from_mapping(self, row: dict, index: int) -> Optional[dict]:
        field_map = self.config.get("field_map") or {}

        def pick(field: str) -> Any:
            mapped = field_map.get(field)
            if mapped:
                value = _dig(row, str(mapped))
                if value not in (None, ""):
                    return value
            for candidate in DEFAULT_FIELD_MAP.get(field, (field,)):
                value = _dig(row, candidate)
                if value not in (None, ""):
                    return value
            return None

        title = pick("title")
        if not title:
            return None
        opp_id = pick("opportunity_id") or _slug(str(title))
        close = pick("close_date")
        opened = pick("open_date")
        return self.make_record(
            opportunity_id=f"{self.source_id}-{opp_id}",
            title=str(title).strip(),
            agency=pick("agency") or self.config.get("agency"),
            close_date=parse_date(close) or _rfc822_date(close),
            open_date=parse_date(opened) or _rfc822_date(opened),
            status=pick("status"),
            url=pick("url") or self.feed_url,
            jurisdiction_code=str(pick("jurisdiction_code") or self.jurisdiction_code),
        )

    def normalize(self, raw: Any) -> list[dict]:
        if self.format == "csv":
            rows = list(csv.DictReader(io.StringIO(raw if isinstance(raw, str) else "")))
        elif self.format == "rss":
            rows = _parse_feed(raw if isinstance(raw, str) else "")
        else:
            rows = self._rest_rows(raw)
        records = [r for i, row in enumerate(rows) if isinstance(row, dict) and (r := self._record_from_mapping(row, i))]
        return records

    def _rest_rows(self, raw: Any) -> list:
        list_path = self.config.get("list_path")
        if list_path:
            rows = _dig(raw, str(list_path))
            if not isinstance(rows, list):
                raise ConnectorError(f"list_path {list_path!r} did not resolve to a list in {self.feed_url}")
            return rows
        if isinstance(raw, list):
            return raw
        if isinstance(raw, dict):
            for key in ("data", "results", "items", "records", "opportunities", "hits"):
                value = raw.get(key)
                if isinstance(value, list):
                    return value
                if isinstance(value, dict):  # e.g. {"data": {"items": [...]}}
                    for inner in ("items", "results", "records", "hits", "oppHits"):
                        if isinstance(value.get(inner), list):
                            return value[inner]
        raise ConnectorError(f"Could not find a JSON list in {self.feed_url}; set list_path in the manifest")


def _rfc822_date(value: Any) -> Optional[str]:
    if not value:
        return None
    try:
        return parsedate_to_datetime(str(value)).date().isoformat()
    except (TypeError, ValueError):
        return None


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _parse_feed(text: str) -> list[dict]:
    """Parse RSS <item> and Atom <entry> without namespace assumptions."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ConnectorError(f"Feed is not valid XML: {exc}") from exc
    rows = []
    for elem in root.iter():
        if _local(elem.tag) not in ("item", "entry"):
            continue
        row: dict[str, Any] = {}
        for child in elem:
            name = _local(child.tag)
            if name == "link":
                row["link"] = child.get("href") or (child.text or "").strip()
            elif name in ("title", "guid", "id", "pubdate", "published", "updated", "summary", "description"):
                row["pubDate" if name == "pubdate" else name] = (child.text or "").strip()
        if row.get("title"):
            rows.append(row)
    return rows
