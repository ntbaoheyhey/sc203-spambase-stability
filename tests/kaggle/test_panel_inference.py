import numpy as np
import pytest
import torch

from sonic_panel.b0 import SAMPLES
from sonic_panel.inference import ConfiguredSonicMaster, segments, selected_prompt


def test_registered_segments_and_prompt_recipe():
    assert segments(30) == [(0, 1323000, 30)]
    assert segments(20) == [(0, 882000, 20), (882000, 438960, 438960 / 44100)]
    assert segments(10)[-1] == (882000, 438960, 438960 / 44100)
    for duration in (10, 20, 30):
        assert sum(min(length, SAMPLES) for _, length, _ in segments(duration)) == SAMPLES
    assert selected_prompt("Keep Case. Another clause", "short") == "Keep Case"
    assert selected_prompt("Keep Case; Another clause", "short") == "Keep Case"
    assert len(selected_prompt(" ".join(map(str, range(20))), "short").split()) == 12
    assert selected_prompt("Any", "empty") == ""
    with pytest.raises(ValueError):
        segments(15)


def test_cache_roundtrip_preserves_transposed_arrays_and_rejects_corruption(tmp_path):
    model = object.__new__(ConfiguredSonicMaster)
    model.cache = tmp_path
    model.device = torch.device("cpu")
    model.memory = {}
    model.cache_identity = {"recipe": "fixture"}
    model.use_cache = True
    expected = torch.arange(40, dtype=torch.float32).reshape(1, 5, 8).transpose(1, 2)
    values = model.cached({"input": "fixture"}, lambda: (expected,))
    model.memory.clear()
    restored = model.cached({"input": "fixture"}, lambda: pytest.fail("Valid cache was recomputed"))
    assert torch.equal(values[0], restored[0])
    assert expected.stride() == restored[0].stride()
    npz = next(tmp_path.glob("*.npz"))
    npz.write_bytes(npz.read_bytes() + b"corrupt")
    model.memory.clear()
    with pytest.raises(ValueError, match="Corrupt"):
        model.cached({"input": "fixture"}, lambda: (expected,))
    assert np.isfinite(restored[0].numpy()).all()
