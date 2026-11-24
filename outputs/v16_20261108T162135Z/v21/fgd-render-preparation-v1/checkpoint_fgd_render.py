"""Archive the prospective CPU render integration; no real data or launch."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,sha,utc

reenter()
dest=Path('outputs/v16_20261108T162135Z/v21/fgd-render-preparation-v1')
dest.mkdir(exist_ok=False)
source=Path('src/sonic_panel/fgd_f0_render.py')
test=Path('tests/v21/test_fgd_f0_render.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_f0_render.py',source)
test.write_text(Path('.qa/v21/scripts/test_fgd_f0_render.py').read_text().replace(
    'import fgd_f0_render as module','import sonic_panel.fgd_f0_render as module'))
subprocess.run(['python3','-m','py_compile',str(source),str(test)],check=True)
with (dest/'tests.log').open('x') as stream:
    run=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21',
        '-p','test_fgd_f0_render.py','-v'],env=dict(os.environ,PYTHONPATH='src:scripts/v20'),
        stdout=stream,stderr=subprocess.STDOUT)
assert run.returncode==0,'Inspect and preserve test evidence before local repair'
for path in (source,test,Path(__file__)):
    shutil.copyfile(path,dest/path.name)
receipt=dict(utc=utc(),status='PREPARED_GATED_CPU_F0_RENDER_NOT_LAUNCHED',tests=12,
    implementation_sha256=sha(source),test_sha256=sha(test),log_sha256=sha(dest/'tests.log'),
    dataset_audio_used=False,real_model_loaded=False,metric_calls=0,training_steps=0,gpu_hours=0,
    remaining='Actual full-support Phase R codec branch, oracle final weights, sigma, mounted original assets and sealed baseline Cv, profiled CPU feasibility, pinned-runtime tests, unique launch plan and scoring integration remain required')
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective CPU render integration\n\n'
        'The unlaunched renderer combines the existing causal/checkpoint and original mounted-asset guards '
        'with a separately profiled CPU execution envelope. It loads exactly the final adapter keys, refuses '
        'base-decoder replacement/nonfinite/partial tensors, and uses the same frozen model, prompt table and '
        'architecture hashes as training. It records each intent before rendering the three paired arms, '
        'preserves failed w=0 observations and pre-export/clipping evidence, and verifies the exact PCM16 '
        'clean reference inherited from the original Cv metric owner. A partial directory is never replayed; '
        'failure evidence and earlier outputs remain intact. Twelve synthetic tests pass. No real model, '
        'dataset audio, metric or GPU was used. The prepared CPU route does not claim measured feasibility: '
        'actual runtime profiling/contracts, immutable launch bindings and scoring integration remain required. '
        'All scientific gates remain closed. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT 5e/F0 render preparation: twelve synthetic tests PASS; CPU-only guarded integration, exact adapter loading, prior Cv reuse and partial-evidence preservation. No real inference, metrics or GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare gated CPU F0 rendering without metric replay',
    'Poll original Phase R and fixed baseline jobs; collect newly terminal original owners once, preserve the active run1400 collector, and prepare gated F0 scoring integration.',
    [dest,source,test,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(receipt),flush=True)
