#!/usr/bin/env python3
"""Expand every published Census county package to the full Gazetteer standard.

Reads the in-repo Census 2024 Gazetteer geography registry
(site/data/national/<state_fips>/counties.json) and the current state-package
index/manifest, then rewrites both county mirrors
(data/states/<XX>/counties.json and site/data/state-packages/<XX>/counties.json)
with one canonical record shape for all 52 jurisdictions / 3,222
counties and county-equivalents. Source counts and verification counts in the
index are preserved; only county-depth metadata is added. County seats are not
in the Gazetteer and remain UNAVAILABLE rather than guessed.
"""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AS_OF = "2026-12-26"
SOURCE = {
    "name": "U.S. Census Bureau 2024 Gazetteer Files",
    "url": "https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_Gaz_counties_national.zip",
    "vintage": 2024,
    "provenance": "OBSERVED",
    "derived_fields": "state_fips/county_fips/parent_geoid/state_geoid/county_geoid and jurisdiction_type are DERIVED from the GEOID and Census name; name, ANSI code, land/water area and center lat/lon are copied from the Gazetteer registry. County seat is UNAVAILABLE (not a Gazetteer field).",
}
FIELDS = ["id","geoid","fips","county_fips","state_fips","state_geoid","county_geoid",
          "parent_geoid","usps","name","basename","type","jurisdiction_type","county_equivalent_type","lsad","ansi_code",
          "land_area_sqmi","water_area_sqmi","lat","lon","center","internal_point","county_seat",
          "vintage","provenance","review_state","source","as_of"]

def jurisdiction_type(name, code):
    n = name.lower()
    if code == "PR": return "municipio"
    if code == "DC": return "district"
    if n.endswith("planning region"): return "planning_region"
    if n.endswith("census area"): return "census_area"
    if n.endswith("municipality"): return "municipality"
    if n.endswith("parish"): return "parish"
    if n.endswith("city and borough"): return "city_and_borough"
    if n.endswith("borough"): return "borough"
    if n.endswith("city"): return "independent_city"
    if n.endswith("county"): return "county"
    return "county_equivalent"

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")

def main():
    index_path = ROOT / "site/data/state-packages/index.json"
    manifest_path = ROOT / "site/data/state-packages/manifest.json"
    index = json.loads(index_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    total = 0
    for pkg in index["packages"]:
        code, fips = pkg["code"], pkg["fips"]
        shard = json.loads((ROOT / f"site/data/national/{fips}/counties.json").read_text())
        counties = []
        for r in shard["records"]:
            geoid = str(r["geoid"])
            counties.append({
                "id": r["id"], "geoid": geoid, "fips": r["fips"],
                "county_fips": geoid[2:], "state_fips": fips,
                "state_geoid": r["state_geoid"], "county_geoid": r["county_geoid"],
                "parent_geoid": r["parent_geoid"], "usps": code, "name": r["name"],
                "basename": "UNAVAILABLE", "type": r["type"],
                "jurisdiction_type": jurisdiction_type(r["name"], code),
                "county_equivalent_type": jurisdiction_type(r["name"], code), "lsad": "UNAVAILABLE",
                "ansi_code": r["ansi_code"], "land_area_sqmi": r["land_area_sqmi"],
                "water_area_sqmi": r["water_area_sqmi"], "lat": r["lat"], "lon": r["lon"],
                "center": {"lat": r["lat"], "lon": r["lon"]},
                "internal_point": {"lat": r["lat"], "lon": r["lon"]},
                "county_seat": "UNAVAILABLE", "vintage": 2024, "provenance": r["provenance"],
                "review_state": r["review_state"], "source": SOURCE["name"], "as_of": AS_OF,
            })
        assert len(counties) == pkg["county_count"], (code, len(counties), pkg["county_count"])
        assert len({c["geoid"] for c in counties}) == len(counties)
        assert all(c["geoid"].startswith(fips) for c in counties)
        total += len(counties)
        doc = {"schema": "icare.state_package.counties.v2", "state_code": code,
               "state_fips": fips, "as_of": AS_OF, "source": SOURCE,
               "count": len(counties), "fields": FIELDS,
               "county_seat_status": "UNAVAILABLE — not published in the Census Gazetteer; never guessed",
               "disclaimer": "Geography/routing only; county type match is never grant eligibility.",
               "counties": counties}
        for rel in [f"data/states/{code}/counties.json",
                    f"site/data/state-packages/{code}/counties.json"]:
            dump(ROOT / rel, doc)
            if rel.startswith("site/"):
                manifest["sha256"][rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        pkg["county_package"] = {"schema": doc["schema"], "status": "expanded",
            "fields": FIELDS, "source": SOURCE["name"], "vintage": 2024, "as_of": AS_OF,
            "county_seat_status": "UNAVAILABLE"}
    assert total == 3222, total
    index["as_of"] = AS_OF
    index["county_expansion"] = {"as_of": AS_OF, "jurisdictions": 52, "counties": total,
        "standard": "Census 2024 Gazetteer full-field county package (schema icare.state_package.counties.v2)",
        "fields": FIELDS, "county_seat_status": "UNAVAILABLE"}
    manifest["as_of"] = AS_OF
    dump(index_path, index); dump(manifest_path, manifest)
    print(f"expanded 52 jurisdictions, {total} counties/county-equivalents")

if __name__ == "__main__":
    main()
