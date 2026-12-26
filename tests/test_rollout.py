import json,glob,os
STAGE=os.path.join(os.path.dirname(__file__),"..")
def load(p): return json.load(open(os.path.join(STAGE,p)))
def test_sources():
    idx=load("site/data/national/sources/index.json"); t=idx["totals"]
    assert t["human_verified"]==591 and t["connected"]==41 and t["listed"]==70 and t["unavailable"]==26
    ids=set()
    for f in glob.glob(os.path.join(STAGE,"site/data/national/sources/*.json")):
        if os.path.basename(f) in ("index.json","manifest.json"): continue
        for e in json.load(open(f))["entries"]:
            assert e["id"] not in ids; ids.add(e["id"])
            if e["verification_level"]=="human_verified":
                assert e["verification"]["evidence"] and e["verified_live_date"]=="2026-12-25"
    assert len(ids)==762
def test_nonprofit():
    idx=load("site/data/national/sources/nonprofit-edu/index.json")
    assert idx["total"]==201 and len(idx["gaps"])==69
def test_criteria_math():
    assert round(200000*0.25/0.75)==66667 and round(215000*0.15)==32250
    c=load("site/data/criteria.json"); assert len(c["sections"])==12 and len(c["templates"])==4
    for s in c["sections"]:
        for i in s["items"]: assert i["source_url"].startswith("http")
if __name__=="__main__":
    test_sources(); test_nonprofit(); test_criteria_math(); print("rollout tests pass")
