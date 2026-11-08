"""Process-local float32 RoPE on MPS only, as prospectively authorized."""
import inspect
import hashlib
import torch


def install():
    import diffusers
    from diffusers.models.transformers import transformer_flux
    assert diffusers.__version__ == '0.30.0'
    original = transformer_flux.rope
    source = inspect.getsource(original)
    assert 'dtype=torch.float64' in source and 'return out.float()' in source

    def rope(pos, dim, theta):
        if pos.device.type != 'mps':
            return original(pos, dim, theta)
        assert dim % 2 == 0
        with torch.autocast('mps', enabled=False):
            scale = torch.arange(0, dim, 2, dtype=torch.float32, device=pos.device) / dim
            omega = 1.0 / (theta ** scale)
            batch_size, seq_length = pos.shape
            out = torch.einsum('...n,d->...nd', pos.float(), omega)
            cos_out, sin_out = torch.cos(out), torch.sin(out)
            stacked_out = torch.stack([cos_out, -sin_out, sin_out, cos_out], dim=-1)
            out = stacked_out.view(batch_size, -1, dim // 2, 2, 2)
            return out.float()

    transformer_flux.rope = rope
    return original, {'module':'diffusers.models.transformers.transformer_flux.rope',
                      'original_source_sha256':hashlib.sha256(source.encode()).hexdigest(),
                      'mps_dtype':'float32','other_devices':'delegate original','package_files_modified':False}
