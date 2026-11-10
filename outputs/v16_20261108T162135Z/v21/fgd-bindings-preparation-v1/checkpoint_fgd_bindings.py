"""Archive tested F0 provenance preparation without opening a scientific gate."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, sha, utc

reenter()
dest=Path('outputs/v16_20261108T162135Z/v21/fgd-bindings-preparation-v1')
dest.mkdir(exist_ok=False)
source=Path('src/sonic_panel/fgd_f0_bindings.py')
test=Path('tests/v21/test_fgd_f0_bindings.py')
assert not source.exists() and not test.exists()
shutil.copyfile('.qa/v21/scripts/fgd_f0_bindings.py',source)
test.write_text(Path('.qa/v21/scripts/test_fgd_f0_bindings.py').read_text().replace(
    'from fgd_f0_bindings import ','from sonic_panel.fgd_f0_bindings import '))
subprocess.run(['python3','-m','py_compile',str(source),str(test)],check=True)
with (dest/'tests.log').open('x') as stream:
    result=subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v21',
        '-p','test_fgd_f0_bindings.py','-v'],env=dict(os.environ,PYTHONPATH='src:scripts/v20'),
        stdout=stream,stderr=subprocess.STDOUT)
assert result.returncode==0,'Inspect original local test output before repair'
for path in [source,test,Path(__file__)]:
    shutil.copyfile(path,dest/path.name)
receipt=dict(utc=utc(),status='PREPARED_TEN_SYNTHETIC_F0_BINDING_TESTS_PASS',tests=10,
    implementation_sha256=sha(source),test_sha256=sha(test),log_sha256=sha(dest/'tests.log'),
    metric_audit_source_sha256=sha('scripts/v20/audit_metric_cache.py'),
    metric_calls=0,real_model_calls=0,gpu_hours=0,real_audio_used=False,phase_r_gate_opened=False,
    remaining='Actual mounted audio/latent verification, render/scoring worker integration and device/quota feasibility remain mandatory; no executable job was launched')
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — original baseline seals and final-checkpoint bindings\n\n'
        'The F0 evaluation preflight now verifies the full causal gate, complete train-dev manifest and whole-source subset, '
        'sigma provenance, uninterrupted oracle training, final checkpoint step/hash/config, immutable evaluation/noise recipe '
        'and matching metric runtime. It verifies every file listed by each original baseline collection, result/lock/audit membership, '
        'all request seals and unique new-request ownership before exposing inherited Cv rows. '
        'Ten synthetic file-based tests passed, including changed metric bytes, a missing seal, partial sources, changed prompts, '
        'wrong final step, dev-based selection, closed causal branch and runtime mismatch. '
        'The module has no model or metric execution entry point. Actual mounted audio/latent checks, render/scoring integration, '
        'remote runtime tests and device/quota feasibility remain required. Evidence: `'+str(dest/'receipt.json')+'`. '
        'No scientific result or training permission is inferred.\n')
progress('RESULT 5e/F0 binding preparation: ten synthetic provenance/seal fault tests PASS; original Cv reuse verified before exposure, no inference/metrics/GPU. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 prepare strict F0 final-checkpoint and seal bindings',
    'Finish ready baseline dispatch, retry the local mnhcutephoomaique observer after lock release, and continue original Phase R polling/collection without duplicating owners.',
    [dest,source,test,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=receipt['status'],tests=10)))
