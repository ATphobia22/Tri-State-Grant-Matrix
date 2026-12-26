import json, hashlib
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
