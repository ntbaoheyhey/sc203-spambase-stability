"""Frozen v29 separation adapters; imported only by Kaggle workers."""
import hashlib
import importlib.metadata
import json
from pathlib import Path

SR = 44100
N = 1320960
SEED = 20261118
MODELS = ('htdemucs', 'scnet_small', 'melband_kj')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def strict_state(model, path):
    import torch
    checkpoint = torch.load(path, map_location='cpu', weights_only=False)
    wrappers = []
    # Packaging conventions only; never drop tensors or load partially.
    for key in ('best_state', 'state', 'state_dict', 'model_state_dict'):
        if key in checkpoint:
            checkpoint = checkpoint[key]
            wrappers.append(key)
    assert isinstance(checkpoint, dict) and checkpoint
    state = {}
    for key, value in checkpoint.items():
        clean = key.removeprefix('module.').removeprefix('_orig_mod.')
        assert clean not in state and isinstance(value, torch.Tensor)
        state[clean] = value
    model.load_state_dict(state, strict=True)
    return dict(checkpoint_container=wrappers, tensors=len(state), strict=True)


class Separator:
    def __init__(self, name, assets, config_root, device='cuda:0'):
        assert Path('/kaggle/input').exists(), 'Models run only on Kaggle'
        import random
        import numpy as np
        import torch
        import yaml
        assert name in MODELS and torch.cuda.is_available()
        random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
        torch.set_num_threads(2)
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cudnn.benchmark = False
        self.name, self.device = name, device
        self.settings = dict(model=name, seed=SEED, precision='float32', batch_size=1,
            shifts=0, tta=False, tf32=False, cudnn_benchmark=False,
            sample_rate=SR, output_clamp=False, device=device)
        if name == 'htdemucs':
            from demucs.pretrained import get_model
            assert importlib.metadata.version('demucs') == '4.0.1'
            original_load = torch.load
            def legacy_load(*args, **kwargs):
                kwargs.setdefault('weights_only', False)
                return original_load(*args, **kwargs)
            torch.load = legacy_load
            try:
                self.model = get_model('htdemucs')
            finally:
                torch.load = original_load
            assert self.model.samplerate == SR and self.model.audio_channels == 2
            self.settings.update(demucs='4.0.1', normalization='mono_mean_std',
                overlap=.25, split=True, segment=[str(m.segment) for m in self.model.models],
                segment_seconds=[float(m.segment) for m in self.model.models],
                accompaniment='sum_native_nonvocal', sources=self.model.sources)
        elif name == 'scnet_small':
            from scnet.SCNet import SCNet
            config = yaml.safe_load((Path(config_root) / 'scnet/config.yaml').read_text())
            self.model = SCNet(**config['model'])
            self.settings.update(strict_state(self.model, assets[name]))
            self.settings.update(normalization='mono_mean_std', overlap=.5,
                segment=20, split=True, accompaniment='sum_native_nonvocal',
                sources=self.model.sources, config=config['model'])
        else:
            from models.bs_roformer.mel_band_roformer import MelBandRoformer
            config = yaml.load((Path(config_root) / 'roformer/config.yaml').read_text(), Loader=yaml.FullLoader)
            self.model = MelBandRoformer(**config['model'])
            self.settings.update(strict_state(self.model, assets[name]))
            self.chunk = config['audio']['chunk_size']
            self.step = self.chunk // config['inference']['num_overlap']
            assert (self.chunk, self.step) == (352800, 176400)
            assert config['model']['num_stems'] == 1 and not config['inference'].get('normalize', False)
            self.settings.update(normalization='none_per_pinned_config', chunk_size=self.chunk,
                num_overlap=config['inference']['num_overlap'], fade_size=self.chunk // 10,
                reflect_border=self.chunk-self.step, accompaniment='mixture_minus_vocal',
                sources=['vocals', 'residual_accompaniment'], config=config['model'])
        self.model = self.model.to(device).eval().requires_grad_(False)
        assert all(p.dtype == torch.float32 for p in self.model.parameters())

    def __call__(self, wave):
        import numpy as np
        import torch
        assert wave.ndim == 2 and wave.shape[0] == 2 and np.isfinite(wave).all()
        x = torch.from_numpy(np.ascontiguousarray(wave, dtype=np.float32)).to(self.device)
        with torch.inference_mode(), torch.autocast('cuda', enabled=False):
            if self.name in ('htdemucs', 'scnet_small'):
                mono = x.mean(0)
                mean, std = mono.mean(), mono.std().clamp_min(1e-8)
                normalized = ((x - mean) / std)[None]
                if self.name == 'htdemucs':
                    from demucs.apply import apply_model
                    stems = apply_model(self.model, normalized, shifts=0, split=True,
                        overlap=.25, device=self.device, progress=False, num_workers=0)[0]
                else:
                    from scnet.apply import apply_model
                    stems = apply_model(self.model, normalized, shifts=0, split=True,
                        segment=20, samplerate=SR, overlap=.5, device=self.device,
                        progress=False, num_workers=0)[0]
                stems = stems * std + mean
                assert stems.shape == (4, 2, wave.shape[-1]) and torch.isfinite(stems).all()
                vi = self.model.sources.index('vocals')
                vocal = stems[vi]
                accompaniment = stems[[i for i in range(4) if i != vi]].sum(0)
            else:
                vocal = self._mel_chunks(x)
                accompaniment = x - vocal
            result = torch.stack([vocal, accompaniment]).float().cpu().numpy()
        assert result.shape == (2, 2, wave.shape[-1]) and np.isfinite(result).all()
        return result

    def _mel_chunks(self, mix):
        """Pinned MSST generic overlap/fade arithmetic, FP32 batch one.

        Preserve the upstream boundary padding and all chunk offsets. Unlike
        the CLI, nonfinite output is rejected instead of silently zero-filled.
        """
        import torch
        import torch.nn.functional as F
        length = mix.shape[-1]
        chunk, step = self.chunk, self.step
        border, fade = chunk-step, chunk//10
        padded = length > 2*border and border > 0
        if padded:
            mix = F.pad(mix, (border, border), mode='reflect')
        window = torch.ones(chunk, dtype=torch.float32, device=mix.device)
        window[:fade] = torch.linspace(0, 1, fade, device=mix.device)
        window[-fade:] = torch.linspace(1, 0, fade, device=mix.device)
        result = torch.zeros_like(mix)
        counter = torch.zeros(mix.shape[-1], dtype=torch.float32, device=mix.device)
        for start in range(0, mix.shape[-1], step):
            part = mix[:, start:start+chunk]
            size = part.shape[-1]
            mode = 'reflect' if size > chunk//2 else 'constant'
            part = F.pad(part, (0, chunk-size), mode=mode)
            estimate = self.model(part[None])
            assert estimate.shape == (1, 2, chunk) and torch.isfinite(estimate).all()
            first, last = start == 0, start+step >= mix.shape[-1]
            weight = window.clone() if first or last else window
            if first: weight[:fade] = 1
            if last: weight[-fade:] = 1
            result[:, start:start+size] += estimate[0, :, :size]*weight[:size]
            counter[start:start+size] += weight[:size]
        assert (counter > 0).all()
        result /= counter
        if padded: result = result[:, border:-border]
        assert result.shape == (2, length) and torch.isfinite(result).all()
        return result
