#!/usr/bin/env python3
"""Build/validate the national source registry from regional JSON files.

Coordinator-owned dedupe + ID check. New code; run locally only on
registry data we produced. Usage:
  build_registry.py <regions_dir> <stage_dir>
Writes stage/site/data/national/sources/{<fips>.json,index.json,manifest.json}
and stage/scripts/national/build_source_registry.py (copy of self).
"""
import hashlib, json, pathlib, re, shutil, sys
from urllib.parse import urlparse

CATEGORIES = ["grants_spoc","emergency_management","housing_community",
 "transportation","environment_water","agriculture","education",
 "health_human_services","economic_development","library_archives",
 "energy","broadband","governor_legislature","open_data"]
LEVELS = {"listed","connected","human_verified","unavailable"}
FIPS = {"AL":"01","AK":"02","AZ":"04","AR":"05","CA":"06","CO":"08","CT":"09",
 "DE":"10","DC":"11","FL":"12","GA":"13","HI":"15","ID":"16","IL":"17",
 "IN":"18","IA":"19","KS":"20","KY":"21","LA":"22","ME":"23","MD":"24",
 "MA":"25","MI":"26","MN":"27","MS":"28","MO":"29","MT":"30","NE":"31",
 "NV":"32","NH":"33","NJ":"34","NM":"35","NY":"36","NC":"37","ND":"38",
 "OH":"39","OK":"40","OR":"41","PA":"42","RI":"44","SC":"45","SD":"46",
 "TN":"47","TX":"48","UT":"49","VT":"50","VA":"51","WA":"53","WV":"54",
 "WI":"55","WY":"56","PR":"72"}

def norm_url(u):
    if not u: return None
    p = urlparse(u.strip())
    host = p.netloc.lower().removeprefix("www.")
    path = re.sub(r"/+$", "", p.path)
    return f"{host}{path}".lower()

def main():
    regions, stage = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    entries, errors = [], []
    for f in sorted(regions.glob("*.json")):
        try:
            data = json.loads(f.read_text())
        except Exception as e:
            errors.append(f"{f.name}: unparseable {e}"); continue
        if isinstance(data, dict):
            data = data.get("entries", [])
        for e in data:
            e["_region_file"] = f.name
            entries.append(e)
    # validate + normalize
    seen_id, seen_url, deduped = {}, {}, []
    duplicates = 0
    for e in entries:
        st = str(e.get("state","")).upper()
        cat = e.get("category")
        if st not in FIPS: errors.append(f"bad state {e}"); continue
        if cat not in CATEGORIES: errors.append(f"bad category {st} {cat}"); continue
        e["state"] = st
        e["state_fips"] = FIPS[st]
        e["id"] = f"us-{st.lower()}-{cat.replace('_','-')}"
        lvl = e.get("verification_level")
        if lvl not in LEVELS: lvl = "listed" if e.get("url") else "unavailable"
        e["verification_level"] = lvl
        if lvl == "unavailable":
            e["url"] = None; e["domain"] = None
        elif e.get("url"):
            e["domain"] = urlparse(e["url"]).netloc.lower().removeprefix("www.")
        else:
            e["verification_level"] = "unavailable"
        e.setdefault("official", bool(e.get("domain") and
            (e["domain"].endswith(".gov") or ".gov." in e["domain"] or
             e["domain"].endswith(".us"))))
        e.setdefault("discovered_via", "regional agent search 2026-12-25")
        e.setdefault("verified_live_date",
                     "2026-12-25" if lvl in ("listed","connected") else None)
        e.setdefault("notes", "")
        e.setdefault("name", f"{st} {cat.replace('_',' ')}")
        if e["id"] in seen_id:
            duplicates += 1
            # keep the stronger verification level
            rank = {"unavailable":0,"listed":1,"connected":2,"human_verified":3}
            old = seen_id[e["id"]]
            if rank[e["verification_level"]] > rank[old["verification_level"]]:
                deduped[deduped.index(old)] = e; seen_id[e["id"]] = e
            continue
        nu = norm_url(e.get("url"))
        if nu and nu in seen_url and seen_url[nu]["state"] == st:
            e.setdefault("notes","")
            e["notes"] = (e["notes"] + f" Same official page as {seen_url[nu]['id']}.").strip()
        elif nu:
            seen_url[nu] = e
        seen_id[e["id"]] = e
        deduped.append(e)
    # coverage: ensure every state x category present
    gaps = []
    for st, fips in FIPS.items():
        for cat in CATEGORIES:
            eid = f"us-{st.lower()}-{cat.replace('_','-')}"
            if eid not in seen_id:
                e = {"id":eid,"state":st,"state_fips":fips,"category":cat,
                     "name":f"{st} {cat.replace('_',' ')}","url":None,
                     "domain":None,"official":False,
                     "discovered_via":"coordinator coverage check 2026-12-25",
                     "verified_live_date":None,
                     "verification_level":"unavailable",
                     "notes":"No entry returned by regional search; UNAVAILABLE, not guessed."}
                deduped.append(e); seen_id[eid] = e
    for e in deduped:
        e.pop("_region_file", None)
        if e["verification_level"] == "unavailable":
            gaps.append(e["id"])
    out = stage/"site/data/national/sources"
    out.mkdir(parents=True, exist_ok=True)
    manifest, index_states = {}, {}
    for st, fips in sorted(FIPS.items(), key=lambda kv: kv[1]):
        shard_entries = sorted([e for e in deduped if e["state"]==st],
                               key=lambda e: CATEGORIES.index(e["category"]))
        shard = {"state":st,"state_fips":fips,"as_of":"2026-12-25",
                 "schema":"tristate.sources.v1",
                 "honesty":"Listed/connected only; not proof of verified facilities, coverage, or eligibility.",
                 "entries":shard_entries}
        blob = json.dumps(shard, indent=1, ensure_ascii=False).encode()
        (out/f"{fips}.json").write_bytes(blob)
        manifest[f"{fips}.json"] = {"sha256":hashlib.sha256(blob).hexdigest(),
                                    "bytes":len(blob),"state":st}
        index_states[st] = {e["category"]: e["verification_level"]
                            for e in shard_entries}
    totals = {"states":len(FIPS),"categories":len(CATEGORIES),
              "entries":len(deduped),
              "registered":sum(1 for e in deduped if e["url"]),
              "unavailable":len(gaps),
              "connected":sum(1 for e in deduped if e["verification_level"]=="connected"),
              "listed":sum(1 for e in deduped if e["verification_level"]=="listed"),
              "duplicates_removed":duplicates}
    index = {"as_of":"2026-12-25","schema":"tristate.sources.v1",
             "categories":CATEGORIES,"totals":totals,"coverage":index_states,
             "gaps_unavailable":sorted(gaps)}
    (out/"index.json").write_text(json.dumps(index,indent=1))
    (out/"manifest.json").write_text(json.dumps(
        {"as_of":"2026-12-25","shards":manifest},indent=1))
    dest = stage/"scripts/national/build_source_registry.py"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(__file__, dest)
    print(json.dumps({"totals":totals,"errors":errors[:20],
                      "error_count":len(errors)},indent=1))

if __name__ == "__main__":
    main()
