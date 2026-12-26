import hashlib, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"id","geoid","fips","county_fips","state_fips","state_geoid","county_geoid",
"parent_geoid","usps","name","basename","type","jurisdiction_type","county_equivalent_type","lsad","ansi_code","land_area_sqmi",
"water_area_sqmi","lat","lon","center","internal_point","county_seat","vintage","provenance","review_state","source","as_of"}

def test_all_52_county_packages_expanded():
    idx = json.loads((ROOT/"site/data/state-packages/index.json").read_text())
    assert idx["county_expansion"]["counties"] == 3222
    total, geoids = 0, set()
    for p in idx["packages"]:
        docs = [json.loads((ROOT/f"data/states/{p['code']}/counties.json").read_text()),
                json.loads((ROOT/f"site/data/state-packages/{p['code']}/counties.json").read_text())]
        assert docs[0] == docs[1]
        doc = docs[0]
        assert doc["schema"] == "icare.state_package.counties.v2"
        assert doc["count"] == p["county_count"] == len(doc["counties"])
        assert doc["source"]["vintage"] == 2024
        total += doc["count"]
        for c in doc["counties"]:
            assert FIELDS <= set(c), (p["code"], c)
            assert c["geoid"].startswith(p["fips"]) and c["state_fips"] == p["fips"]
            assert c["county_fips"] == c["geoid"][2:]
            assert c["center"] == {"lat": c["lat"], "lon": c["lon"]}
            assert c["county_seat"] == "UNAVAILABLE"
            assert c["geoid"] not in geoids; geoids.add(c["geoid"])
    assert total == len(geoids) == 3222

def test_county_manifest_hashes():
    m = json.loads((ROOT/"site/data/state-packages/manifest.json").read_text())["sha256"]
    for rel, h in m.items():
        if rel.endswith("/counties.json"):
            assert hashlib.sha256((ROOT/rel).read_bytes()).hexdigest() == h
