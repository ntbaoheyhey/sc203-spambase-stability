from importlib.util import module_from_spec, spec_from_file_location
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


def test_publish_is_repeatable_and_rejects_conflicts(tmp_path):
    manifest = tmp_path / "rows.jsonl"
    release.publish(manifest, b"first\n")
    release.publish(manifest, b"first\n")
    with pytest.raises(ValueError, match="differs"):
        release.publish(manifest, b"second\n")
    assert manifest.read_bytes() == b"first\n"
