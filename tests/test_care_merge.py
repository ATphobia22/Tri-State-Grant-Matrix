"""I-CARE-GODFirst merge: care module, framework data, guardrails."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARE = (ROOT / "site" / "care.html").read_text(encoding="utf-8")
FRAMEWORK = json.loads((ROOT / "site" / "data" / "care-framework.json").read_text(encoding="utf-8"))


def test_care_module_features_present():
    for phrase in [
        "Franchise of Grace", "Beacons of Light", "Crisis Watch",
        "Positive News First", "Lighthouse Test", "One Front Door",
        "Neighbors Across Borders", "Generational Integrity",
        "Document Center", "How to Be a Beacon", "Oak Grove Mercy",
        "a mistake is not a person's whole story",
    ]:
        assert phrase in CARE, phrase


def test_song_player_no_autoplay_and_credit():
    assert "autoplay" not in CARE
    assert 'preload="metadata"' in CARE
    assert "./audio/oak-grove-mercy.mp3" in CARE
    assert "used with his permission" in CARE
    assert FRAMEWORK["song"]["bytes"] == 4433396
    assert FRAMEWORK["song"]["autoplay"] is False
    assert FRAMEWORK["song"]["lyrics_displayed"] is False


def test_guardrails_and_framing():
    assert "Every family is home" in CARE
    assert "never a gate on who is served" in CARE
    assert "UNAVAILABLE" in CARE
    assert "tel:911" in CARE and "tel:988" in CARE and "tel:211" in CARE
    assert FRAMEWORK["guardrails"]["human_authority_final"] is True
    assert FRAMEWORK["crisis_watch"]["dimensions"] == [
        "Financial", "Psychological/Emotional", "Physical", "Vocational", "Spiritual",
    ]
    assert len(FRAMEWORK["crisis_watch"]["horizons"]) == 3


def test_merge_record_exists():
    doc = (ROOT / "docs" / "enterprise" / "ICARE-GODFIRST-MERGE.md").read_text(encoding="utf-8")
    assert "Not integrated, with reason" in doc
    assert "Source repository is **read-only reference**" in doc
