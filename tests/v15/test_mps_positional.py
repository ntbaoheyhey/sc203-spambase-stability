import sys
from pathlib import Path
import pytest
import torch

sys.path.insert(0, str(Path('scripts/v15').resolve()))
from mps_positional import install


def test_non_mps_delegates_original_exactly():
    from diffusers.models.transformers import transformer_flux
    original, receipt = install()
    try:
        pos = torch.arange(9, dtype=torch.float32).reshape(1, 9)
        assert torch.equal(transformer_flux.rope(pos, 16, 10000), original(pos, 16, 10000))
        assert receipt['package_files_modified'] is False
    finally:
        transformer_flux.rope = original


@pytest.mark.skipif(not torch.backends.mps.is_available(), reason='MPS unavailable')
def test_mps_rope_is_finite_float32_with_identity_at_zero():
    from diffusers.models.transformers import transformer_flux
    original, receipt = install()
    try:
        pos = torch.arange(645, dtype=torch.float32, device='mps').reshape(1, 645)
        with torch.autocast('mps', dtype=torch.float16):
            result = transformer_flux.rope(pos, 16, 10000)
        assert result.dtype == torch.float32
        assert result.shape == (1, 645, 8, 2, 2)
        assert torch.isfinite(result).all().item()
        assert torch.equal(result[0, 0].cpu(), torch.eye(2).expand(8, 2, 2))
        assert receipt['mps_dtype'] == 'float32'
    finally:
        transformer_flux.rope = original
