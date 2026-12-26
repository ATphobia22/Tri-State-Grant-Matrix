#!/usr/bin/env python3
"""Generate per-state steward agent registry from the source registry.

Reads site/data/national/sources/{FIPS}.json + federal.json + supplemental.json
and writes data/registry/agents/<STATE>.json (x52 + FEDERAL), an index, and a
compact site summary site/data/agents/index.json for the dashboard.

Existing agent files keep their runtime state (last_run, status, counts,
evidence pointers); only ownership/schedule/check definitions are refreshed.
Stdlib only. Human authority final: agents propose, people approve.
"""
import json, os, sys, hashlib
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "site/data/national/sources")
OUT = os.path.join(ROOT, "data/registry/agents")
SITE_OUT = os.path.join(ROOT, "site/data/agents")

CHECKS = ["liveness", "redirect_canonical", "content_hash_change", "deadline_scan"]
# Rotation: 52 states + federal sharded across the four 6h slots of a day,
# so each agent runs once daily and each 6h run touches ~13 agents.
SLOTS = 4

def load(p):
    with open(p) as f: return json.load(f)

def agent_for(code, name, fips, entries, slot, existing):
    owned = [e["id"] for e in entries]
    counts = {"owned": len(entries),
              "registered": sum(1 for e in entries if e.get("url")),
              "unavailable": sum(1 for e in entries if not e.get("url")),
              "connected": sum(1 for e in entries if e.get("verification_level") == "connected"),
              "human_verified": sum(1 for e in entries if e.get("verification_level") == "human_verified"),
              "listed": sum(1 for e in entries if e.get("verification_level") == "listed"),
              "broken": 0, "stale": 0}
    prev = existing or {}
    return {
        "schema": "icare.state-agent.v1",
        "agent_id": f"agent-{code.lower()}",
        "jurisdiction_code": code,
        "jurisdiction_name": name,
        "state_fips": fips,
        "role": "state steward: auto-update, verify, propose fixes; human approves",
        "registry": f"site/data/national/sources/{fips}.json" if fips else "site/data/national/sources/federal.json",
        "sources_owned": owned,
        "schedule": {"cadence_hours": 24, "rotation_slot_utc": slot,
                     "slot_anchor": "slot = (utc_hour // 6) matches rotation_slot_utc",
                     "runtime": "github-actions steward.py (zero-dollar); worker cron dispatcher prepared"},
        "checks": CHECKS,
        "auto_fix_policy": "safe canonical redirect only, with evidence; all else human review queue",
        "counts": {**counts, "broken": prev.get("counts", {}).get("broken", 0),
                   "stale": prev.get("counts", {}).get("stale", 0)},
        "status": prev.get("status", "registered"),
        "last_run": prev.get("last_run"),
        "last_verified": prev.get("last_verified"),
        "next_run_slot_utc": slot,
        "evidence_log": prev.get("evidence_log", f"site/data/agents/evidence/{code}.json"),
        "review_queue": prev.get("review_queue", []),
        "honesty": "Listed/connected is source identity only; never proof of facilities, coverage, or eligibility.",
    }

def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(SITE_OUT, exist_ok=True)
    states = []
    for fn in sorted(os.listdir(SRC)):
        if fn[:-5].isdigit() and fn.endswith(".json"):
            d = load(os.path.join(SRC, fn))
            states.append((d["state"], d.get("state_name", d["state"]), d["state_fips"], d["entries"]))
    states.sort(key=lambda s: s[2])
    agents = []
    for i, (code, name, fips, entries) in enumerate(states):
        path = os.path.join(OUT, f"{code}.json")
        existing = load(path) if os.path.exists(path) else None
        a = agent_for(code, name, fips, entries, i % SLOTS, existing)
        json.dump(a, open(path, "w"), indent=1); agents.append(a)
    fed = load(os.path.join(SRC, "federal.json"))["entries"]
    supp_path = os.path.join(SRC, "supplemental.json")
    supp = load(supp_path)["entries"] if os.path.exists(supp_path) else []
    path = os.path.join(OUT, "FEDERAL.json")
    existing = load(path) if os.path.exists(path) else None
    fa = agent_for("FEDERAL", "Federal + supplemental", None, fed + supp, 0, existing)
    fa["registry"] = "site/data/national/sources/federal.json + supplemental.json"
    json.dump(fa, open(path, "w"), indent=1); agents.append(fa)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    index = {"schema": "icare.state-agents.index.v1", "generated_at": now,
             "agents": len(agents), "state_agents": len(states),
             "sources_owned_total": sum(a["counts"]["owned"] for a in agents),
             "rotation_slots": SLOTS,
             "agents_summary": [{k: a[k] for k in ("agent_id","jurisdiction_code","jurisdiction_name","state_fips","status","last_run","last_verified","next_run_slot_utc","counts")} for a in agents]}
    json.dump(index, open(os.path.join(OUT, "index.json"), "w"), indent=1)
    json.dump(index, open(os.path.join(SITE_OUT, "index.json"), "w"), indent=1)
    print(f"agents={len(agents)} states={len(states)} sources={index['sources_owned_total']}")

if __name__ == "__main__":
    main()
