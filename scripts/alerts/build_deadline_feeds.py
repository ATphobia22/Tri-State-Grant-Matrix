#!/usr/bin/env python3
"""Build deadline alert feeds (RSS + iCalendar) for i-CARE GODFirst USA.

Reads the two deadline sources already published by the site and emits two
static files any free reader/calendar can subscribe to -- no server, no
account, no push service, no API key:

  site/data/discovery.json  Grants.gov discovery snapshots (6h refresh)
  site/data/catalog.json    curated catalog; `deadline` is the safe date,
                            `status` carries CONFLICT / gate detail verbatim

  -> site/alerts.xml        RSS 2.0, one item per upcoming deadline
  -> site/deadlines.ics     iCalendar, one all-day event per deadline,
                            with 7-day and 1-day VALARM reminders

Honesty rules (same as the dashboard):
  * A date is emitted only if it parses exactly as published
    (catalog: YYYY-MM-DD, discovery: MM/DD/YYYY). Empty/invalid dates are
    counted as UNAVAILABLE in the feed description, never invented.
  * Past deadlines and dates beyond --horizon-days (default 400; this drops
    far-future rolling placeholders such as 2076 close dates) are excluded
    and counted, not silently hidden.
  * Time of day is not in either source, so calendar events are all-day and
    every entry says to verify the exact cutoff in the official notice.
  * Catalog CONFLICT status text is carried verbatim; the catalog date is
    the earlier/safe date, labeled as such.

Alert semantics: an RSS item's GUID is source+id+date, so a reader surfaces
an item when a deadline first appears or its date changes -- not on every
regeneration. The calendar UID is source+id (stable), so a changed date
updates the existing event in a subscribed calendar.

Regeneration is churn-free: if the new feeds differ from the existing ones
only in build timestamps (lastBuildDate / DTSTAMP), the existing files are
left untouched, so the 6-hour workflow commits only on real changes.

Standard library only. Exit code 0 on success (including "no upcoming
deadlines"); nonzero only on unreadable/invalid input files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

DEFAULT_SITE_BASE = "https://tri-state-grant-matrix.pages.dev/"
CLOSING_SOON_DAYS = 45  # matches the dashboard's "Closing soon" pill


@dataclass
class Deadline:
    source: str            # "Grants.gov discovery" | "Catalog (safe date)"
    ident: str             # stable id within the source
    title: str
    when: date
    url: str
    detail: str = ""       # agency / status text, verbatim where curated
    topics: list = field(default_factory=list)
    checked: str = ""      # ISO timestamp/date the source was last checked

    @property
    def guid(self) -> str:
        raw = f"{self.source}|{self.ident}|{self.when.isoformat()}"
        return "urn:icare-deadline:" + hashlib.sha256(raw.encode()).hexdigest()[:32]

    @property
    def uid(self) -> str:
        raw = f"{self.source}|{self.ident}"
        return hashlib.sha256(raw.encode()).hexdigest()[:32] + "@icare-godfirst-usa"


def parse_discovery_date(value):
    """Grants.gov closeDate is MM/DD/YYYY or empty. Anything else: None."""
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return datetime.strptime(value.strip(), "%m/%d/%Y").date()
    except ValueError:
        return None


def parse_catalog_date(value):
    """Catalog deadline is YYYY-MM-DD or null. Anything else: None."""
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def load_discovery(path):
    """Return (deadlines, unavailable_count). Dedupes by opportunity id,
    merging the topics a hit was discovered under."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    by_id, undated, unavailable = {}, set(), 0
    topics = data.items() if isinstance(data, dict) else []
    for topic, bucket in topics:
        if not isinstance(bucket, dict):
            continue
        checked = str(bucket.get("checked") or "")
        for hit in bucket.get("hits") or []:
            if not isinstance(hit, dict) or not hit.get("id"):
                unavailable += 1
                continue
            ident = str(hit["id"])
            when = parse_discovery_date(hit.get("closeDate"))
            if when is None:
                # Count each opportunity once, and only if no other topic
                # bucket carries a parseable date for the same id.
                if ident not in by_id and ident not in undated:
                    undated.add(ident)
                continue
            undated.discard(ident)
            if ident in by_id:
                if topic not in by_id[ident].topics:
                    by_id[ident].topics.append(topic)
                continue
            by_id[ident] = Deadline(
                source="Grants.gov discovery",
                ident=ident,
                title=str(hit.get("title") or f"Grants.gov opportunity {ident}").strip(),
                when=when,
                url=f"https://www.grants.gov/search-results-detail/{ident}",
                detail=str(hit.get("agency") or "").strip(),
                topics=[topic],
                checked=checked,
            )
    return list(by_id.values()), unavailable + len(undated)


def load_catalog(path):
    """Return (deadlines, unavailable_count). Programs without a published
    deadline are UNAVAILABLE, never assigned a guessed date."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    programs = data.get("programs") if isinstance(data, dict) else []
    out, unavailable = [], 0
    for prog in programs or []:
        if not isinstance(prog, dict):
            continue
        when = parse_catalog_date(prog.get("deadline"))
        if when is None:
            unavailable += 1
            continue
        out.append(Deadline(
            source="Catalog (safe date)",
            ident=str(prog.get("id") or prog.get("name") or "program"),
            title=str(prog.get("name") or prog.get("id") or "Catalog program").strip(),
            when=when,
            url=str(prog.get("official") or prog.get("deadline_source") or ""),
            detail=str(prog.get("status") or "").strip(),
            topics=[t for t in [prog.get("scope"), prog.get("sector")] if t],
            checked=str(prog.get("deadline_checked") or data.get("as_of") or ""),
        ))
    return out, unavailable


def select(deadlines, today, horizon_days):
    """Split into (upcoming, past_count, beyond_horizon_count), sorted."""
    upcoming, past, beyond = [], 0, 0
    limit = today + timedelta(days=horizon_days)
    for d in deadlines:
        if d.when < today:
            past += 1
        elif d.when > limit:
            beyond += 1
        else:
            upcoming.append(d)
    upcoming.sort(key=lambda d: (d.when, d.title.lower()))
    return upcoming, past, beyond


def pub_datetime(checked, fallback):
    """RSS pubDate = when the source was checked, not build time, so a
    6-hour regeneration does not make old items look new."""
    if checked:
        try:
            dt = datetime.fromisoformat(checked.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            pass
        try:
            d = date.fromisoformat(checked[:10])
            return datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        except ValueError:
            pass
    return fallback


def describe(d, today):
    # No "in N days" here: it would go stale between real changes and
    # force churn commits. Readers/calendars compute countdowns live;
    # the dashboard panel does too.
    parts = [f"Deadline {d.when.isoformat()}.",
             f"Source: {d.source}."]
    if d.topics:
        parts.append("Topic/scope: " + ", ".join(d.topics) + ".")
    if d.detail:
        parts.append(d.detail if d.detail.endswith(".") else d.detail + ".")
    if d.checked:
        parts.append(f"Source checked: {d.checked}.")
    parts.append("Exact cutoff time is controlled only by the official "
                 "notice/source -- verify there before relying on this date.")
    return " ".join(parts)


def build_rss(items, today, now, site_base, counts):
    base = site_base if site_base.endswith("/") else site_base + "/"
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "<channel>",
        "<title>i-CARE GODFirst USA — Grant Deadline Alerts</title>",
        f"<link>{xml_escape(base)}dashboard</link>",
        f'<atom:link href="{xml_escape(base)}alerts.xml" rel="self" '
        'type="application/rss+xml"/>',
        "<description>Upcoming grant deadlines from Grants.gov discovery "
        "snapshots and the curated catalog safe dates. A new item appears "
        "when a deadline first appears or its date changes. Dates are as "
        "published by the source; missing dates are UNAVAILABLE, never "
        f"invented ({counts}). Verify eligibility and the exact cutoff in "
        "the official notice. No server push: your RSS reader polls this "
        "file.</description>",
        "<language>en-us</language>",
        f"<lastBuildDate>{format_datetime(now)}</lastBuildDate>",
        "<ttl>360</ttl>",  # hint only: readers may poll every 6 hours
    ]
    for d in items:
        days = (d.when - today).days
        lines += [
            "<item>",
            f"<title>Deadline {d.when.isoformat()} — {xml_escape(d.title)}</title>",
            f"<link>{xml_escape(d.url or base + 'dashboard')}</link>",
            f'<guid isPermaLink="false">{d.guid}</guid>',
            f"<pubDate>{format_datetime(pub_datetime(d.checked, now))}</pubDate>",
            f"<category>{xml_escape(d.source)}</category>",
            f"<category>{'Closing soon' if days <= CLOSING_SOON_DAYS else 'Open'}</category>",
            f"<description>{xml_escape(describe(d, today))}</description>",
            "</item>",
        ]
    lines += ["</channel>", "</rss>", ""]
    return "\n".join(lines)


def ics_escape(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;")
                .replace(",", "\\,").replace("\r\n", "\\n").replace("\n", "\\n"))


def ics_fold(line):
    """Fold to <=75 octets per RFC 5545, never splitting a UTF-8 sequence."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode("utf-8")) > 73 and cur:
            out.append(cur)
            cur = " " + ch
        else:
            cur += ch
    out.append(cur)
    return out


def build_ics(items, today, now, counts):
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//i-CARE GODFirst USA//Deadline Alerts//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:i-CARE Grant Deadlines",
        "X-WR-CALDESC:Upcoming grant deadlines (Grants.gov discovery + "
        "catalog safe dates). All-day events: exact cutoff time is in the "
        f"official notice only. {counts}.",
        "REFRESH-INTERVAL;VALUE=DURATION:PT6H",
        "X-PUBLISHED-TTL:PT6H",
    ]
    for d in items:
        lines += [
            "BEGIN:VEVENT",
            f"UID:{d.uid}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{d.when.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(d.when + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{ics_escape('Grant deadline — ' + d.title)}",
            f"DESCRIPTION:{ics_escape(describe(d, today))}",
        ]
        if d.url:
            lines.append(f"URL:{d.url}")
        lines.append("CATEGORIES:" + ics_escape(d.source))
        for trigger, label in (("-P7D", "7 days"), ("-P1D", "1 day")):
            lines += [
                "BEGIN:VALARM",
                "ACTION:DISPLAY",
                f"TRIGGER:{trigger}",
                f"DESCRIPTION:{ics_escape(f'Grant deadline in {label}: ' + d.title)}",
                "END:VALARM",
            ]
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    folded = []
    for line in lines:
        folded.extend(ics_fold(line))
    return "\r\n".join(folded) + "\r\n"


def _normalized(text):
    """Strip build timestamps so unchanged feeds compare equal."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"<lastBuildDate>[^<]*</lastBuildDate>", "", text)
    text = re.sub(r"DTSTAMP:[^\r\n]*", "", text)
    return text


def write_if_changed(path, content):
    """Write only on a real change. Returns True if written."""
    path = Path(path)
    if path.exists() and _normalized(path.read_text(encoding="utf-8")) == _normalized(content):
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="")
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--discovery", default="site/data/discovery.json")
    ap.add_argument("--catalog", default="site/data/catalog.json")
    ap.add_argument("--out-rss", default="site/alerts.xml")
    ap.add_argument("--out-ics", default="site/deadlines.ics")
    ap.add_argument("--site-base", default=DEFAULT_SITE_BASE,
                    help="public origin the site/ files are served from")
    ap.add_argument("--horizon-days", type=int, default=400)
    ap.add_argument("--today", default=None,
                    help="YYYY-MM-DD override (tests); default: today UTC")
    args = ap.parse_args(argv)

    today = date.fromisoformat(args.today) if args.today else datetime.now(timezone.utc).date()
    now = datetime.now(timezone.utc)

    try:
        disc, disc_unavail = load_discovery(args.discovery)
        cat, cat_unavail = load_catalog(args.catalog)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read deadline sources: {exc}", file=sys.stderr)
        return 1

    items, past, beyond = select(disc + cat, today, args.horizon_days)
    counts = (f"{len(items)} upcoming deadlines listed; {past} past, "
              f"{beyond} beyond the {args.horizon_days}-day horizon, and "
              f"{disc_unavail + cat_unavail} with UNAVAILABLE dates excluded")

    rss_written = write_if_changed(args.out_rss, build_rss(items, today, now, args.site_base, counts))
    ics_written = write_if_changed(args.out_ics, build_ics(items, today, now, counts))
    print(f"deadlines: {counts}")
    print(f"{args.out_rss}: {'written' if rss_written else 'unchanged'}; "
          f"{args.out_ics}: {'written' if ics_written else 'unchanged'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
