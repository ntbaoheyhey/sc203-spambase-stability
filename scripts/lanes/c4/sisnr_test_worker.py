"""Kaggle-only SI-SNR source and numerical controls before public outcomes."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import time


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    from src.lanes.c4.eval.c1_runtime import materialize
    materialize(json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text()), Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import torch
    torch.set_num_threads(2)
    from src.lanes.c4.eval.sisnr import controls, evaluate
    out = Path('c4-sisnr-tests'); out.mkdir(exist_ok=False)
    checked = controls()
    example = evaluate([[3., -.5, 2., 7.]], [[2.5, 0., 2., 8.]])
    result = dict(status='COMPLETE_C4_SISNR_TESTS', all_pass=all(checked.values()),
                  controls=checked, tests=len(checked), example=example,
                  source_hashes=spec['source_hashes'],
                  packages={name:importlib.metadata.version(name) for name in ['torch','numpy']},
                  runtime_lock_sha256=hashlib.sha256(Path('runtime-lock.json').read_bytes()).hexdigest(),
                  public_waveform_reads=0, model_calls=0, training_steps=0,
                  wall_s=time.perf_counter()-started, gpu_h=0,
                  scope='Synthetic SI-SNR controls only; historical paper environment remains unresolved')
    (out/'result.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    assert result['all_pass']
