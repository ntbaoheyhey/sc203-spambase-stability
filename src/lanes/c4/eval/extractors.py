"""C1 native vocal estimates with explicit residual accompaniment; Kaggle only."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def mounted(pattern, digest):
    found = [p for p in (Path('/')/'kaggle/input').rglob(pattern)
             if p.is_file() and sha(p) == digest]
    if len(found) != 1:
        raise ValueError('Pinned extractor asset is not uniquely mounted: '+pattern)
    return found[0]


def prepare_runtime(pin, bundle):
    from .c1_runtime import materialize
    materialize(bundle, Path.cwd())
    runtime = mounted('k0-stage/result.json', pin['runtime_sha256']).parent
    for row in pin['wheels']['files']:
        assert sha(runtime/'wheels'/row['filename']) == row['sha256']
    os.environ['PIP_NO_INDEX'] = '1'
    os.environ['PIP_FIND_LINKS'] = str(runtime/'wheels')
    from kaggle_runtime import configure
    runtime_receipt = configure()
    stage = mounted('v29-train-stage/result.json', pin['stage_sha256']).parent
    for row in pin['assets']:
        assert sha(stage/row['path']) == row['sha256']
    archive = mounted('analysis-wheels.bin', pin['analysis_wheels']['archive_sha256'])
    wheel_dir = Path('c4-extractor-wheels'); wheel_dir.mkdir(exist_ok=True)
    with tarfile.open(archive) as tar:
        assert all(m.isfile() and Path(m.name).name == m.name for m in tar.getmembers())
        tar.extractall(wheel_dir, filter='data')
    wheels = []
    for row in pin['analysis_wheels']['files']:
        target = wheel_dir/row['filename']; assert sha(target) == row['sha256']
        wheels.append(str(target))
    wheels += [str(stage/r['path']) for r in pin['assets'] if r['kind'] == 'wheel']
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', *wheels], check=True)
    os.environ['TORCH_HOME'] = str(Path.cwd()/'c4-demucs-cache')
    cache = Path(os.environ['TORCH_HOME'])/'hub/checkpoints'; cache.mkdir(parents=True, exist_ok=True)
    for row in pin['demucs_checkpoints']:
        source = mounted(row['file'], row['sha256'])
        shutil.copyfile(source, cache/row['file'])
        assert sha(cache/row['file']) == row['sha256']
    return {r['model']: str(stage/r['path']) for r in pin['assets'] if r['kind'] == 'checkpoint'}, runtime_receipt


class ResidualExtractor:
    def __init__(self, name, assets, config_root, device='cuda:0'):
        assert (Path('/')/'kaggle/input').is_dir()
        from separator_adapters import Separator
        self.native = Separator(name, assets, config_root, device)
        self.settings = dict(self.native.settings, native_accompaniment_policy=self.native.settings['accompaniment'],
            accompaniment='input_mixture_minus_unchanged_native_vocal', residual_mode=True)

    def __call__(self, wave):
        import numpy as np
        if wave.dtype != np.float32 or wave.ndim != 2 or wave.shape[0] != 2 or not np.isfinite(wave).all():
            raise ValueError('Expected finite stereo float32, channels first')
        native = self.native(wave)
        vocal = native[0]
        accompaniment = wave-vocal
        result = np.stack([vocal, accompaniment])
        assert result.shape == native.shape and np.isfinite(result).all()
        assert np.array_equal(result[0], native[0])
        error = float(np.max(np.abs(result.astype(np.float64).sum(axis=0)-wave.astype(np.float64))))
        return result, dict(native_vocal_unchanged=True, reconstruction_max_absolute_error=error,
            reconstruction_interpretation='Floating-point algebraic control, not separator quality',
            input_array_sha256=hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest())
