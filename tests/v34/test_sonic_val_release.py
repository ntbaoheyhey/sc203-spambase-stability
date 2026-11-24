from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import pytest


path = Path(__file__).resolve().parents[2] / "scripts/v34/release_sonic_val.py"
spec = spec_from_file_location("sonic_val_release_c1", path)
release = module_from_spec(spec)
spec.loader.exec_module(release)


def test_verified_recordings_stay_in_one_role_and_one_track():
    s, e = release.STAGES["selection"], release.STAGES["evaluation"]
    roles = {"03": s, "04": e, "05": e, "06": e, "07": s, "08": e, "09": e}
    pairs = [("04", "10"), ("10", "03"), ("05", "06"), ("07", "historical"), ("08", "07")]
    assert release.retained_sources(roles, {"historical"}, pairs) == {"03", "05", "09"}


def test_c1_185_uses_confirmed_links_and_preserves_original_rows(tmp_path):
    pairs_path = (release.ROOT / "outputs/lanes/c3/sonic_eval_v35"
                  / "sc203-c3-v34-val-train-recording-id7-r1/pairs.csv")
    pairs = release.c1_185_links(pairs_path)
    excluded = {"1808180", "1879672", "1948933", "2137220"}
    assert len(pairs) == 5 and {val_id for val_id, _ in pairs} == excluded
    assert sorted(peer for val_id, peer in pairs if val_id == "1879672") == ["1907216", "2035796"]

    directory = release.ROOT / "docs/v35/sonic_val"
    original = (directory / "evaluation.jsonl").read_bytes().splitlines(keepends=True)
    eligible = [line for line in original if json.loads(line)["source_id"] not in excluded]
    assert len(original) == 2149 and len(eligible) == 2121
    assert (directory / "evaluation_c1_186.jsonl").read_bytes() == b"".join(eligible)

    altered = tmp_path / "pairs.csv"
    altered.write_bytes(pairs_path.read_bytes().replace(b"UNRESOLVED", b"VERIFIED_MATCH"))
    with pytest.raises(ValueError, match="C1-185"):
        release.c1_185_links(altered)


def test_publish_is_repeatable_and_rejects_conflicts(tmp_path):
    manifest = tmp_path / "rows.jsonl"
    release.publish(manifest, b"first\n")
    release.publish(manifest, b"first\n")
    with pytest.raises(ValueError, match="differs"):
        release.publish(manifest, b"second\n")
    assert manifest.read_bytes() == b"first\n"
