"""Pinned HTDemucs analysis wrapper. Inference is Kaggle-only."""
import argparse
import hashlib
import json
from pathlib import Path

SETTINGS = dict(model='htdemucs', demucs='4.0.1', shifts=0, overlap=.25,
                split=True, seed=20261113, precision='float32', normalization='mono_mean_std')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def cache_key(waveform_sha256, settings=None, checkpoint_hashes=None):
    return hashlib.sha256(json.dumps(dict(waveform=waveform_sha256,
        settings=settings or SETTINGS, checkpoints=checkpoint_hashes or []),
        sort_keys=True).encode()).hexdigest()


def measures(vocal, mixture, sr):
    import numpy as np
    vocal = np.asarray(vocal, dtype=np.float64)
    mixture = np.asarray(mixture, dtype=np.float64)
    if vocal.shape != mixture.shape or mixture.ndim != 2 or mixture.shape[0] != 2:
        raise ValueError('Expected equal stereo arrays [2, frames]')
    if not np.isfinite(vocal).all() or not np.isfinite(mixture).all():
        raise ValueError('Non-finite audio')
    vr = np.sqrt(np.mean(vocal*vocal)); mr = np.sqrt(np.mean(mixture*mixture))
    relative = float(20*np.log10(max(vr, 1e-12)/max(mr, 1e-12)))
    n = round(sr*.1); frames = mixture.shape[-1]//n
    if not frames:
        raise ValueError('At least one complete 100 ms frame is required')
    vf = np.sqrt(np.mean(vocal[:, :frames*n].reshape(2, frames, n)**2, axis=(0, 2)))
    mf = np.sqrt(np.mean(mixture[:, :frames*n].reshape(2, frames, n)**2, axis=(0, 2)))
    active = float(np.mean((mf > 1e-8) & (vf >= .1*mf)))
    label = 'vocal' if relative >= -15 and active >= .30 else (
        'no_vocal' if relative <= -30 or active <= .05 else 'ambiguous')
    return relative, active, label


class StemCache:
    def __init__(self, cache, device='cuda:0'):
        assert Path('/kaggle/input').exists(), 'Project compute is Kaggle-only'
        import importlib.metadata
        import os
        import random
        import numpy as np
        import torch
        from demucs.pretrained import get_model
        assert importlib.metadata.version('demucs') == SETTINGS['demucs']
        assert device.startswith('cuda') and torch.cuda.is_available()
        random.seed(SETTINGS['seed']); np.random.seed(SETTINGS['seed'])
        torch.manual_seed(SETTINGS['seed']); torch.set_num_threads(2)
        original = torch.load
        def load(*args, **kwargs):
            kwargs.setdefault('weights_only', False)
            return original(*args, **kwargs)
        torch.load = load
        try:
            self.model = get_model(SETTINGS['model']).to(device).eval()
        finally:
            torch.load = original
        assert self.model.samplerate == 44100 and self.model.audio_channels == 2
        assert all(p.dtype == torch.float32 for p in self.model.parameters())
        self.device = device
        self.cache = Path(cache); self.cache.mkdir(parents=True, exist_ok=True)
        self.checkpoints = [dict(file=p.name, sha256=sha(p), bytes=p.stat().st_size)
            for p in sorted(Path(os.environ['TORCH_HOME']).rglob('*.th'))]
        assert self.checkpoints

    def separate(self, path, expected_sha256=None):
        import numpy as np
        import soundfile as sf
        import torch
        from demucs.apply import apply_model
        digest = sha(path)
        if expected_sha256:
            assert digest == expected_sha256
        key = cache_key(digest, checkpoint_hashes=self.checkpoints)
        dest = self.cache/(key+'.npz'); metadata = self.cache/(key+'.json')
        if dest.exists() and metadata.exists():
            record = json.loads(metadata.read_text())
            assert record['stems_sha256'] == sha(dest) and record['clean_sha256'] == digest
            return dict(record, cache_hit=True)
        wave, sr = sf.read(path, dtype='float32', always_2d=True)
        assert sr == 44100 and wave.shape[1] == 2 and np.isfinite(wave).all()
        x = torch.from_numpy(wave.T.copy()); mono = x.mean(0)
        mean, std = mono.mean(), mono.std().clamp_min(1e-8)
        with torch.inference_mode():
            separated = apply_model(self.model, ((x-mean)/std)[None].to(self.device),
                device=self.device, shifts=0, split=True, overlap=.25,
                progress=False, num_workers=0)[0].cpu()*std+mean
        vocal = separated[self.model.sources.index('vocals')].numpy()
        drums = separated[self.model.sources.index('drums')].numpy()
        rel, active, label = measures(vocal, x.numpy(), sr)
        np.savez_compressed(dest, vocals=vocal, drums=drums, sr=np.int32(sr))
        record = dict(clean_sha256=digest, stems_file=str(dest), stems_sha256=sha(dest),
            stems_bytes=dest.stat().st_size, rel_db=rel, active_frac=active,
            vocal_class=label, cache_key=key, settings=SETTINGS, checkpoints=self.checkpoints)
        metadata.write_text(json.dumps(record, indent=2)+'\n')
        return dict(record, cache_hit=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('audio'); parser.add_argument('--cache', required=True)
    parser.add_argument('--sha256'); parser.add_argument('--device', default='cuda:0')
    args = parser.parse_args()
    print(json.dumps(StemCache(args.cache, args.device).separate(args.audio, args.sha256)))


if __name__ == '__main__':
    main()
