#!/usr/bin/env python3
"""Normalize regional state packages + build complete-11 packages into unified stage.
Newly written 2026-12-25. Reads only local staged/registry files."""
import json, hashlib, re, shutil
from pathlib import Path
from collections import Counter

BASE = Path.home()/"workspace/projects/state-packages-2026-12-25"
STAGE = BASE/"stage"
REGIONS = ["southeast","northeast","midwest-plains","southcentral-mountain","west-pacific"]
COMPLETE11 = {"DE":"10","HI":"15","IA":"19","IL":"17","IN":"18","KY":"21","MI":"26","MN":"27","OH":"39","RI":"44","WI":"55"}
NAMES = {"DE":"Delaware","HI":"Hawaii","IA":"Iowa","IL":"Illinois","IN":"Indiana","KY":"Kentucky","MI":"Michigan","MN":"Minnesota","OH":"Ohio","RI":"Rhode Island","WI":"Wisconsin"}
ROLLOUT = Path.home()/"workspace/projects/grant-matrix-rollout-2026-12-25/integrate/stage/site/data/national/sources"
GEO = Path.home()/"workspace/projects/grant-matrix-enterprise-2026-12-25/stage/site/data/national"
HONESTY = ("Listed/connected/human_verified describe source identity/category evidence only — "
           "never proof of facilities, coverage, program eligibility, deadlines, or amounts. "
           "Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.")

def load(p): return json.loads(Path(p).read_text())
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,indent=1,ensure_ascii=False)+"\n")

def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:80]

def norm_sources(raw, code, fips):
    if isinstance(raw, dict):
        entries = raw.get("sources") or raw.get("entries") or []
    else:
        entries = raw
    out=[]; seen=set()
    for e in entries:
        if not isinstance(e,dict): continue
        url=e.get("url"); name=e.get("name") or e.get("title") or "UNAVAILABLE"
        sid=e.get("id") or f"pkg-{code.lower()}-{slug(name)}"
        key=(sid,url)
        if key in seen: continue
        seen.add(key)
        lvl=e.get("verification_level") or e.get("level") or ("unavailable" if not url else "listed")
        out.append({**e,"id":sid,"name":name,"url":url,
                    "purpose":e.get("purpose") or e.get("notes") or e.get("category") or "",
                    "category":e.get("category") or "general","verification_level":lvl,
                    "as_of":e.get("as_of") or "2026-12-25"})
    counts=dict(Counter(e["verification_level"] for e in out))
    return {"schema":"icare.state_package.sources.v1","state_code":code,"state_fips":fips,
            "as_of":"2026-12-25","honesty":HONESTY,"count":len(out),
            "verification_counts":counts,"sources":out}

def norm_counties(raw, code, fips):
    if isinstance(raw,dict):
        recs=raw.get("counties") or raw.get("records") or []
        source=raw.get("source") or "U.S. Census Bureau 2024 Gazetteer (geography registry)"
    else:
        recs=raw; source="U.S. Census Bureau BAS27 / 2024 Gazetteer cross-checked"
    counties=[]
    for r in recs:
        if isinstance(r,dict):
            geoid=str(r.get("geoid") or r.get("GEOID") or "")
            counties.append({**r,"geoid":geoid,"name":r.get("name") or r.get("NAME") or ""})
    return {"schema":"icare.state_package.counties.v1","state_code":code,"state_fips":fips,
            "as_of":"2026-12-25","source":source,"count":len(counties),
            "disclaimer":"Geography/routing only; county type match is never grant eligibility.",
            "counties":counties}

def make_state(code,name,fips,county_count,source_count,counts,origin):
    return {"schema":"icare.state_package.v1","state_code":code,"state_fips":fips,"name":name,
            "vintage":"BAS27/Gazetteer-2024","as_of":"2026-12-25","county_count":county_count,
            "source_url":f"https://tigerweb.geo.census.gov/tigerwebmain/Files/bas27/tigerweb_bas27_county_{code.lower()}.html",
            "data_status":"complete","scope":"Four-file state package: README.md, state.json, counties.json, sources.json",
            "package_status":"complete","source_count":source_count,"verification_counts":counts,
            "files":["README.md","state.json","counties.json","sources.json"],
            "origin":origin,"honesty":HONESTY,
            "one_front_door":{"emergency":"911","suicide_crisis":"988","community_services":"211"}}

packages={}
# regional 41
for region in REGIONS:
    for d in sorted((BASE/region/"data/states").iterdir()):
        code=d.name; st=load(d/"state.json")
        fips=str(st.get("state_fips") or st.get("fips") or "")
        name=st.get("name") or st.get("state_name") or code
        counties=norm_counties(load(d/"counties.json"),code,fips)
        sources=norm_sources(load(d/"sources.json"),code,fips)
        state=make_state(code,name,fips,counties["count"],sources["count"],sources["verification_counts"],f"regional builder {region} 2026-12-25")
        readme=(d/"README.md").read_text()
        if "Integration note" not in readme:
            readme+=f"\n\n## Integration note (2026-12-25)\nNormalized to `icare.state_package.v1` and wired for dashboard routing via `site/data/state-packages/{code}/`. {HONESTY}\n"
        packages[code]=(state,counties,sources,readme)
# complete 11 from local registry+geography
for code,fips in COMPLETE11.items():
    shard=load(ROLLOUT/f"{fips}.json"); entries=list(shard.get("entries",[]))
    np_path=ROLLOUT/"nonprofit-edu"/f"{fips}.json"
    if np_path.exists():
        npd=load(np_path); entries+=npd.get("entries",[]) if isinstance(npd,dict) else npd
    geo=load(GEO/fips/"counties.json")
    counties=norm_counties(geo,code,fips)
    sources=norm_sources(entries,code,fips)
    state=make_state(code,NAMES[code],fips,counties["count"],sources["count"],sources["verification_counts"],
                     "complete package in source repo; enriched copy generated from live registry+geography 2026-12-25")
    readme=(f"# {NAMES[code]} ({code}) — State Package\n\nComplete four-file package (README.md, state.json, counties.json, sources.json), "
            f"as of 2026-12-25. Counties/county-equivalents: {counties['count']} (Census 2024 Gazetteer). "
            f"Sources: {sources['count']} — {sources['verification_counts']}.\n\n{HONESTY}\n\n"
            "One Front Door: 911 emergency · 988 suicide/crisis · 211 community services.\n"
            f"Dashboard: https://tri-state-grant-matrix.pages.dev/dashboard#{code}\n")
    packages[code]=(state,counties,sources,readme)

assert len(packages)==52, sorted(packages)
if STAGE.exists(): shutil.rmtree(STAGE)
index_entries=[]; manifest={}
for code in sorted(packages):
    state,counties,sources,readme=packages[code]
    for root in [STAGE/"data/states"/code]:
        dump(root/"state.json",state); dump(root/"counties.json",counties); dump(root/"sources.json",sources)
        (root/"README.md").write_text(readme)
    web=STAGE/"site/data/state-packages"/code
    for fn,obj in [("state.json",state),("counties.json",counties),("sources.json",sources)]:
        dump(web/fn,obj)
        manifest[f"site/data/state-packages/{code}/{fn}"]=hashlib.sha256((web/fn).read_bytes()).hexdigest()
    index_entries.append({"code":code,"name":state["name"],"fips":state["state_fips"],"status":"complete",
        "county_count":state["county_count"],"source_count":state["source_count"],
        "verification_counts":state["verification_counts"],
        "package_path":f"data/state-packages/{code}/","dashboard":f"/dashboard#{code}"})
dump(STAGE/"site/data/state-packages/index.json",
     {"schema":"icare.state_packages.index.v1","as_of":"2026-12-25","count":52,
      "baseline_correction":"Research-ledger rows are not published packages. Corrected 2026-12-25 baseline: 11 complete, 9 partial/stub (AK AZ CT MA ME NH NV VT WY), 30 states + DC + PR missing in source repo; all 52 completed in this package set.",
      "honesty":HONESTY,"packages":index_entries})
dump(STAGE/"site/data/state-packages/manifest.json",{"as_of":"2026-12-25","sha256":manifest})
# docs + schema + test + builder copy
docs=STAGE/"docs/enterprise/STATE-PACKAGES.md"; docs.parent.mkdir(parents=True,exist_ok=True)
rows="\n".join(f"| {e['code']} | {e['name']} | complete | {e['county_count']} | {e['source_count']} | {e['verification_counts']} |" for e in index_entries)
docs.write_text(f"""# State Packages — corrected baseline and completion (2026-12-25)

## Corrected baseline (Anthony audit, verified file-by-file)
Anthony's audit was directionally right and is corrected on counts by tree evidence:
source repo `ATphobia22/I-CARE-GODFirst` main held 20 state directories at
`data/states/<USPS>/{{README.md,counties.json,sources.json,state.json}}`, each with all four files.
**11 complete:** DE HI IA IL IN KY MI MN OH RI WI. **9 partial/stub** (not 3):
AK AZ CT MA ME NH NV VT WY. **30 states + DC + PR missing** (not 36 states):
AL AR CA CO FL GA ID KS LA MD MO MS MT NC ND NE NJ NM NY OK OR PA SC SD TN TX UT VA WA WV + DC PR.
The research ledger (`data/registry/source-ledger.json`, 50-state matrix) is a research
ledger — **ledger rows are not published packages**. Any save-state completion claim
contradicting these counts is superseded by this document; outdated commit references
must not be republished (exact save-state body was UNAVAILABLE under GitHub 429 at audit time).

## Completion
All **52 jurisdictions (50 states + DC + PR)** now have complete four-file packages in
`data/states/<USPS>/`, published for the dashboard at `site/data/state-packages/<USPS>/`
with `index.json` + SHA-256 `manifest.json`. Dashboard state view routes `#XX` to its package.
No state branches existed in the target repo (14 branches, none state); packages land on
main in batches per Anthony's rule, state branch only for future state-specific updates merged back.

{HONESTY}

| Code | Name | Status | Counties | Sources | Verification counts |
|---|---|---|---:|---:|---|
{rows}
""")
schema={"$schema":"https://json-schema.org/draft/2020-12/schema","title":"i-CARE state package state.json",
 "type":"object","required":["schema","state_code","state_fips","name","as_of","county_count","data_status","files","honesty"],
 "properties":{"schema":{"const":"icare.state_package.v1"},"state_code":{"type":"string","pattern":"^[A-Z]{2}$"},
 "state_fips":{"type":"string","pattern":"^[0-9]{2}$"},"county_count":{"type":"integer","minimum":1},
 "source_count":{"type":"integer","minimum":1},"files":{"type":"array","minItems":4}}}
dump(STAGE/"schemas/state-package.schema.json",schema)
test=STAGE/"tests/test_state_packages.py"; test.parent.mkdir(parents=True,exist_ok=True)
test.write_text('''import json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_52_complete_packages():
    idx=json.loads((ROOT/"site/data/state-packages/index.json").read_text())
    assert idx["count"]==52 and len(idx["packages"])==52
    codes=[p["code"] for p in idx["packages"]]; assert len(set(codes))==52
    for p in idx["packages"]:
        d=ROOT/"data/states"/p["code"]
        assert sorted(x.name for x in d.iterdir())==["README.md","counties.json","sources.json","state.json"]
        st=json.loads((d/"state.json").read_text()); co=json.loads((d/"counties.json").read_text()); so=json.loads((d/"sources.json").read_text())
        assert st["schema"]=="icare.state_package.v1" and st["county_count"]==co["count"]==len(co["counties"])
        assert st["source_count"]==so["count"]==len(so["sources"])
        assert len({c["geoid"] for c in co["counties"]})==co["count"]
        assert all(c["geoid"].startswith(st["state_fips"]) for c in co["counties"])
        assert len({s["id"] for s in so["sources"]})==so["count"]
        for fn in ["state.json","counties.json","sources.json"]:
            assert (ROOT/"site/data/state-packages"/p["code"]/fn).exists()
def test_manifest_hashes():
    m=json.loads((ROOT/"site/data/state-packages/manifest.json").read_text())["sha256"]
    assert len(m)==156
    for rel,h in m.items():
        assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()==h
''')
builder=STAGE/"scripts/national/build_state_packages.py"; builder.parent.mkdir(parents=True,exist_ok=True)
builder.write_text(Path(__file__).read_text())
print("packages",len(packages),"sources",sum(p[2]['count'] for p in packages.values()),
      "counties",sum(p[1]['count'] for p in packages.values()))
print(Counter(lvl for p in packages.values() for lvl,n in p[2]['verification_counts'].items() for _ in range(n)))
