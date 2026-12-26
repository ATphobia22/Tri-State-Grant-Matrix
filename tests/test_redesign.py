"""Full-map redesign contract tests (newly written, 2026-12-25)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
DASH = (ROOT / "site/dashboard.html").read_text(encoding="utf-8")
HEADERS = (ROOT / "site/_headers").read_text(encoding="utf-8")
GEO = json.loads((ROOT / "site/data/us-states.geojson").read_text(encoding="utf-8"))


def test_identity_and_no_georgia_default():
    assert "i-CARE GODFirst Edition" in DASH
    assert "i-CARE USA" not in DASH
    assert "Georgia (GA) — i-CARE" not in DASH
    assert "United States — All States" in DASH
    assert "every family is home" in DASH


def test_map_layers_player_packet_settings():
    for marker in ["leaflet@1.9.4", "tile.openstreetmap.org", "us-states.geojson",
                   "lyrStates", "lyrLights", "catfilter", "verfilter",
                   "Accessible state list", "Oak Grove Mercy", "playbtn",
                   "window.print()", "packetbtn", "settingsbtn",
                   "tel:911", "tel:988", "tel:211", "Entity-Relationship (ER) Diagram",
                   "National Rollout", "GODFirst AI Guardrails"]:
        assert marker in DASH, marker
    assert "autoplay" not in DASH.lower().replace("never autoplays", "")


def test_geojson_52_states():
    feats = GEO["features"]
    assert len(feats) == 52
    codes = {f["properties"]["usps"] for f in feats}
    assert {"IN", "GA", "TX", "PR", "DC", "AK", "HI", "WY"} <= codes
    assert "Census" in GEO["attribution"]


def test_csp_origins_scoped():
    assert "https://cdn.jsdelivr.net" in HEADERS
    assert "https://tile.openstreetmap.org" in HEADERS
    assert "frame-ancestors 'none'" in HEADERS
    assert "object-src 'none'" in HEADERS
