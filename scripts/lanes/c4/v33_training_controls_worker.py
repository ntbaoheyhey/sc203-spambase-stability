"""Run budget/admission controls on Kaggle CPU without model or audio access."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected
    out = Path('c4-v33-training-controls'); out.mkdir(exist_ok=False)
    with (out/'tests.log').open('w') as stream:
        process = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s',
            'tests/lanes/c4', '-p', 'test_v33_training.py', '-v'], stdout=stream, stderr=subprocess.STDOUT)
    result = dict(status='COMPLETE_C4_V33_TRAINING_CONTROLS', all_pass=process.returncode == 0,
        source_hashes=spec['source_hashes'], test_log_sha256=hashlib.sha256((out/'tests.log').read_bytes()).hexdigest(),
        wall_s=time.perf_counter()-started, gpu_h=0, real_audio_reads=0, metric_calls=0,
        scope='Synthetic training authority, fixed two-T4 reservation, concurrent budget cap; no C2 mechanics')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    assert result['all_pass'], 'Preserve failed controls log'
