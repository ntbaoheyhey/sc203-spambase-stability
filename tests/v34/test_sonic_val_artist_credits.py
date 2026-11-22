from pathlib import Path
import sys

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts/v34"))
from sonic_val_artist_credits import DIRECTORY, read_credits, registered, summarize, track_url


def test_unknown_credits_keep_tracks_in_the_primary_denominator():
    def row(sid):
        return dict(source_id=sid, focus_union=True, vocal_label="vocal", focus_fault="dark")
    result = summarize([row("s")], [row("a"), row("a"), row("b"), row("c"), row("d")],
                       {"s": "Band", "a": "Band", "b": "Band", "c": None, "d": None})["vocal"]
    assert (result["tracks"], result["variants"], result["named_tracks"], result["named_variants"]) == (4, 5, 2, 3)
    assert (result["credits"], result["largest_credit"], result["tracks_sharing_selector_credit"]) == (1, 2, 2)


def test_rejects_credit_attached_to_a_different_track_or_role(tmp_path):
    selector, evaluation = registered()
    raw = (DIRECTORY / "artist_credits.csv").read_text()
    bad = tmp_path / "credits.csv"
    bad.write_text(raw.replace(",separator_selection,", ",held_out_for_design,", 1))
    with pytest.raises(ValueError, match="wrong role"):
        read_credits(bad, selector, evaluation)
    assert track_url("https://www.jamendo.com/track/12345/title", "12345")
    assert not track_url("https://www.jamendo.com/track/123456/title", "12345")


def test_released_rosters_reproduce_the_credit_panel():
    selector, evaluation = registered()
    groups = read_credits(DIRECTORY / "artist_credits.csv", selector, evaluation)
    report = summarize(selector, evaluation, groups)
    assert len(groups) == 331 and report["selector"]["named_tracks"] == 24
    assert (report["focus_union"]["tracks"], report["focus_union"]["variants"]) == (279, 1580)
    assert groups["1374050"] == "Serge Quadrado"
