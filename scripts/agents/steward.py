#!/usr/bin/env python3
"""Per-state steward loop: liveness, redirect/canonical, content-hash change,
deadline scan. Runs in GitHub Actions (zero-dollar) in 6h rotation slots.

Auto-fix policy (human authority final):
- Safe canonical redirect (same registrable domain, https, final 200):
  recorded as a PROPOSED fix in the review queue with evidence. Applied to
  the source registry only with --apply-safe-redirects (explicit human/CI
  policy decision), never silently by default.
- Everything else (dead, moved domain, content change, deadline found):
  flagged in review queue with timestamps. Eligibility/deadline facts are
  NEVER changed by the steward.
Stdlib only. Usage: steward.py [--slot N] [--state IN] [--dry-run]
                     [--apply-safe-redirects] [--max-sources N]
"""
import argparse, hashlib, json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AGENTS = os.path.join(ROOT, "data/registry/agents")
SRC = os.path.join(ROOT, "site/data/national/sources")
EVID = os.path.join(ROOT, "site/data/agents/evidence")
UA = {"User-Agent": "iCARE-GODFirst-steward/1.0 (+https://tri-state-grant-matrix.pages.dev)"}
DEADLINE_RE = re.compile(r"(deadline|due date|closes?|submission).{0,60}?(\d{4}-\d{2}-\d{2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4})", re.I)

def now(): return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
def load(p):
    with open(p) as f: return json.load(f)
def save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w"), indent=1)
def registrable(host):
    parts = (host or "").lower().split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host

def check_url(url, timeout=20):
    """Return evidence dict; never raises."""
    ev = {"url": url, "checked_at": now(), "status": None, "final_url": None,
          "redirected": False, "content_sha256": None, "deadline_signals": [],
          "verdict": "unreachable", "error": None}
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(262144)
            ev["status"] = r.status; ev["final_url"] = r.geturl()
            ev["redirected"] = r.geturl() != url
            ev["content_sha256"] = hashlib.sha256(body).hexdigest()
            text = body.decode("utf-8", "ignore")
            ev["deadline_signals"] = [m.group(0)[:120] for m in DEADLINE_RE.finditer(text)][:5]
            ev["verdict"] = "connected" if r.status == 200 else f"http_{r.status}"
    except urllib.error.HTTPError as e:
        ev["status"] = e.code; ev["final_url"] = e.geturl()
        ev["redirected"] = e.geturl() != url
        ev["verdict"] = "bot_wall" if e.code in (401, 403, 429) else f"http_{e.code}"
    except Exception as e:  # DNS/TLS/timeout: labeled, not deleted
        ev["error"] = f"{type(e).__name__}: {e}"[:200]
    return ev

def safe_redirect(old, ev):
    if not ev["redirected"] or ev["status"] != 200 or not ev["final_url"]:
        return False
    o, n = urlparse(old), urlparse(ev["final_url"])
    return n.scheme == "https" and registrable(o.hostname) == registrable(n.hostname)

def run_agent(agent, entries, args):
    by_id = {e["id"]: e for e in entries}
    evidence, queue = [], list(agent.get("review_queue", []))
    broken = stale = checked = 0
    for sid in agent["sources_owned"]:
        e = by_id.get(sid)
        if not e or not e.get("url"):
            continue
        if args.max_sources and checked >= args.max_sources:
            break
        checked += 1
        ev = check_url(e["url"]); ev["source_id"] = sid
        prev_hash = e.get("content_sha256")
        ev["content_changed"] = bool(prev_hash and ev["content_sha256"] and prev_hash != ev["content_sha256"])
        evidence.append(ev)
        if ev["verdict"] not in ("connected", "bot_wall"):
            broken += 1
            queue.append({"type": "broken", "source_id": sid, "at": ev["checked_at"],
                          "detail": ev["verdict"], "url": e["url"], "action": "human_review"})
        elif safe_redirect(e["url"], ev):
            item = {"type": "safe_redirect_proposal", "source_id": sid, "at": ev["checked_at"],
                    "from": e["url"], "to": ev["final_url"], "action": "approve_or_apply_safe"}
            queue.append(item)
            if args.apply_safe_redirects and not args.dry_run:
                e["url"] = ev["final_url"]; e["domain"] = urlparse(ev["final_url"]).hostname
                item["applied_at"] = now()
        if ev["content_changed"]:
            stale += 1
            queue.append({"type": "content_changed", "source_id": sid, "at": ev["checked_at"],
                          "action": "human_review_deadlines_eligibility"})
        if ev["deadline_signals"]:
            queue.append({"type": "deadline_signal", "source_id": sid, "at": ev["checked_at"],
                          "signals": ev["deadline_signals"], "action": "human_verify_before_publish"})
        if not args.dry_run and ev["content_sha256"]:
            e["content_sha256"] = ev["content_sha256"]
            e["last_checked_at"] = ev["checked_at"]
    agent["last_run"] = now()
    if checked:
        agent["last_verified"] = agent["last_run"]
    agent["status"] = "current" if broken == 0 else "attention"
    agent["counts"]["broken"] = broken; agent["counts"]["stale"] = stale
    agent["review_queue"] = queue[-200:]
    return evidence, checked

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int, default=(datetime.now(timezone.utc).hour // 6))
    ap.add_argument("--state")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply-safe-redirects", action="store_true")
    ap.add_argument("--max-sources", type=int, default=0)
    args = ap.parse_args()
    total = 0
    for fn in sorted(os.listdir(AGENTS)):
        if not fn.endswith(".json") or fn == "index.json":
            continue
        agent = load(os.path.join(AGENTS, fn))
        if args.state and agent["jurisdiction_code"] != args.state.upper():
            continue
        if not args.state and agent["schedule"]["rotation_slot_utc"] != args.slot:
            continue
        if agent["state_fips"]:
            shard_path = os.path.join(SRC, f"{agent['state_fips']}.json")
            shard = load(shard_path); entries = shard["entries"]
            evidence, checked = run_agent(agent, entries, args)
            if not args.dry_run:
                save(shard_path, shard)
        else:
            fed = load(os.path.join(SRC, "federal.json")); supp = load(os.path.join(SRC, "supplemental.json"))
            evidence, checked = run_agent(agent, fed["entries"] + supp["entries"], args)
            if not args.dry_run:
                save(os.path.join(SRC, "federal.json"), fed); save(os.path.join(SRC, "supplemental.json"), supp)
        total += checked
        print(f"{agent['agent_id']}: checked={checked} status={agent['status']} queue={len(agent['review_queue'])}")
        if not args.dry_run:
            save(os.path.join(AGENTS, fn), agent)
            save(os.path.join(EVID, f"{agent['jurisdiction_code']}.json"),
                 {"agent_id": agent["agent_id"], "run_at": agent["last_run"], "evidence": evidence})
    print(f"total_checked={total} slot={args.slot} dry_run={args.dry_run}")

if __name__ == "__main__":
    main()
