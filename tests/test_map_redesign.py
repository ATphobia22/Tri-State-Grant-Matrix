import pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
D=(ROOT/"site/dashboard.html").read_text()
H=(ROOT/"site/_headers").read_text()
def test_map_fit_and_clusters():
    assert "US_BOUNDS" in D and "fitBounds(US_BOUNDS" in D
    assert "markerClusterGroup" in D and "spiderfyOnMaxZoom" in D
    assert "circleMarker([rec.lat,rec.lon],{radius:Math" not in D  # giant blobs gone
    assert "lhIcon" in D and "fixAntimeridian" in D
def test_interactivity():
    for x in ["mapsearch","basemap","locateme","fullscreenmap","bindTooltip","stateStyle","legendbox"]:
        assert x in D, x
def test_mini_player():
    assert 'id="playerpanel" hidden' in D and "expandbtn" in D
    assert "autoplay" not in D.lower().replace("never autoplays","").replace("no autoplay","")
def test_headers():
    assert "tile.opentopomap.org" in H and "geolocation=(self)" in H
def test_checklist_honest():
    assert D.split("rolloutlist")[1].split("</ul>")[0].count("✅")==6
    assert "no server push, no email" in D
