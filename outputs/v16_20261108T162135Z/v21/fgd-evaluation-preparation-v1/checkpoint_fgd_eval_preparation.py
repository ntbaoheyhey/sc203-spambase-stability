"""Archive tested F0 pairing/Cv-reuse preparation without real inference."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0]=['scripts/v21','.qa/v21/scripts']
from phase_r_step import reenter,progress,checkpoint,sha,utc
from fgd_f0_evaluation import NOISE_RECIPE

reenter()
dest=Path('outputs/v16_20261108T162135Z/v21/fgd-evaluation-preparation-v1')
dest.mkdir(exist_ok=False)
source=Path('src/sonic_panel/fgd_f0_evaluation.py')
test=Path('tests/v21/test_fgd_f0_evaluation.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_f0_evaluation.py',source)
test.write_text(Path('.qa/v21/scripts/test_fgd_f0_evaluation.py').read_text().replace(
    'from fgd_f0_evaluation import ','from sonic_panel.fgd_f0_evaluation import '))
subprocess.run(['python3','-m','py_compile',str(source),str(test)],check=True)
with (dest/'canonical-import-tests.log').open('x') as stream:
    run=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21',
        '-p','test_fgd_f0_evaluation.py','-v'],env=dict(os.environ,PYTHONPATH='src'),stdout=stream,stderr=subprocess.STDOUT)
assert run.returncode==0,'Inspect preserved test log before repairing local code'
for path in [source,test,Path(__file__)]:shutil.copyfile(path,dest/path.name)
(dest/'noise-recipe.json').write_text(json.dumps(NOISE_RECIPE,indent=2)+'\n')
receipt=dict(utc=utc(),status='PREPARED_ELEVEN_SYNTHETIC_EVALUATION_TESTS_PASS',tests=11,
    implementation_sha256=sha(source),test_sha256=sha(test),log_sha256=sha(dest/'canonical-import-tests.log'),
    noise_recipe_sha256=sha(dest/'noise-recipe.json'),metric_calls=0,real_model_calls=0,gpu_hours=0,
    phase_r_gate_opened=False,real_audio_used=False,
    remaining='Guarded actual dev generation/scoring integration, final checkpoint/evaluation bindings and pinned remote runtime tests remain required before any F0 launch')
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — prospective paired evaluation and sealed Cv reuse\n\n'
        'Eleven synthetic tests verify sample-specific deterministic Gaussian perturbations independent of shard/order, '
        'separate condition/latent RNG domains, one shared latent and unchanged prompt across all three arms, '
        'stereo RMS matching including silence, finite/dtype/shape checks and unchanged input bytes. '
        'The off-path check compares float32 bit patterns, distinguishing signed zero; a failed equality is retained as a failed sanity observation. '
        'The clean-codec adapter reads the original fixed-baseline rows, requires whole source ownership and the same runtime, '
        'and exposes no metric callback: Cv is inherited from its original sealed owner without decoding or scoring again. '
        'The eventual executor must still verify the original collection/metric seals before using those rows. '
        'These local synthetic tests are not real F0 results or pinned-runtime validation. '
        'Actual guarded dev generation/scoring integration, immutable final-checkpoint bindings and a remote runtime test remain required. '
        'Evidence: `'+str(dest/'receipt.json')+'`. No training, real-model call, audio access or GPU spend occurred.\n')
progress('RESULT 5e/F0 evaluation preparation: eleven synthetic/canonical-import tests PASS; deterministic paired noise, bit-pattern off path and inherited original Cv ownership; no real inference, metrics or GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare paired F0 evaluation and sealed Cv reuse',
    'Collect runtime-only dry-runs and launch remaining unique baseline owners after verification; continue Phase R and gated F0 integration without opening training gates.',
    [dest,source,test,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=receipt['status'],tests=11)))
