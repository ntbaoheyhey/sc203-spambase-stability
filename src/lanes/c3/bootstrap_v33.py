"""Check a leased GPU runtime and the pinned wheel mount without science."""
import json
from pathlib import Path
import platform
import time
from .verify_bootstrap_archive import verify_archive


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir()
    started = time.monotonic()
    candidates = list((Path('/') / 'kaggle/input').rglob('offline-wheels.bin'))
    assert len(candidates) == 1
    proof = verify_archive(candidates[0], spec)
    import numpy
    import torch
    assert numpy.__version__ == '2.1.3'
    assert torch.cuda.is_available() and torch.cuda.device_count() == 2
    names = [torch.cuda.get_device_name(index) for index in range(2)]
    assert names == ['Tesla T4', 'Tesla T4']
    result = dict(status='PASS', bootstrap_pass=True, account=spec['account'],
        campaign='v33', task='D.2', python=platform.python_version(), numpy=numpy.__version__,
        torch=torch.__version__, cuda=torch.version.cuda, gpu_names=names,
        scientific_computation=False, models_or_waveforms_loaded=False,
        wall_s=time.monotonic()-started, **proof)
    out = Path('c3-v33-bootstrap')
    out.mkdir(exist_ok=True)
    (out / 'result.json').write_text(json.dumps(result, indent=2) + '\n')

