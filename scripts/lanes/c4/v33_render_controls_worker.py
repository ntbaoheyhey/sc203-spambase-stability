"""Run rendering admission and unchanged training controls on Kaggle CPU."""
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
    out = Path('c4-v33-render-controls'); out.mkdir(exist_ok=False)
    outcomes = []
    for name in ['test_v33_training.py', 'test_v33_render.py']:
        with (out/(name+'.log')).open('w') as stream:
            result = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests/lanes/c4',
                                     '-p', name, '-v'], stdout=stream, stderr=subprocess.STDOUT)
        outcomes.append(dict(suite=name, passed=result.returncode == 0))
    result = dict(status='COMPLETE_C4_RENDER_CONTROLS', all_pass=all(r['passed'] for r in outcomes),
        source_hashes=spec['source_hashes'], suites=outcomes, training_controls=11, render_controls=10,
        wall_s=time.perf_counter()-started, gpu_h=0, real_audio_reads=0, model_calls=0, metric_calls=0,
        scope='Oracle and native-Sonic metadata admission; C2 numerical renderer proof remains separately pinned')
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    assert result['all_pass'], 'Preserve failed controls'
