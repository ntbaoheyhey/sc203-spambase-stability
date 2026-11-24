"""Archive paired F0 templates and local contracts; no scientific execution."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'src', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from paired_oracle_worker_v22 import main as worker

reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v22/paired-f0-preparation-v1'
assert not dest.exists()
dest.mkdir(parents=True)
files = {
    'paired_oracle_worker_v22.py': '.qa/v21/scripts/paired_oracle_worker_v22.py',
    'sonic_panel/paired_decoder_training.py': 'src/sonic_panel/paired_decoder_training.py',
    'sonic_panel/dft.py': 'src/sonic_panel/dft.py',
    **{'sonic_panel/'+name+'.py': 'src/sonic_panel/'+name+'.py'
       for name in ('fgd','fgd_training','fgd_contracts','fgd_budget')},
    'tests/v22/test_paired_decoder_training.py': 'tests/v22/test_paired_decoder_training.py',
    'tests/v22/test_dft.py': 'tests/v22/test_dft.py',
}
subprocess.run(['python3','-m','py_compile', *files.values()], check=True)
with (dest/'tests.log').open('x') as stream:
    result = subprocess.run(['.qa/v14-device/bin/python','-m','unittest','discover','-s','tests/v22','-p','test_*.py','-v'],
        env=dict(os.environ, PYTHONPATH='src'), stdout=stream, stderr=subprocess.STDOUT)
assert result.returncode == 0
log = (dest/'tests.log').read_text()
assert 'Ran 19 tests' in log and log.rstrip().endswith('OK')
for relative, original in files.items():
    target = dest/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(original, target)
old = base/'v21/fgd-f0-preparation-v2/spec.json'
specs, guards = [], []
for arm in ('FGD','DFT'):
    spec = copy.deepcopy(read(old))
    spec.update(schema='sc203-v22-paired-f0-template-v1', arm=arm, created_utc=utc(),
        original_preparation=dict(path=str(old), sha256=sha(old)), matched_plans=None,
        metric_binding=None, source_hashes={name:sha(path) for name,path in files.items()},
        implementation_sha256=sha('src/sonic_panel/'+arm.lower()+'.py'))
    spec['execution'].update(arm=arm, total_t4_hour_cap=8,
        budget_accounting='All allocated devices, whole hard timeout, prior failed/successful arm attempts and outstanding arm reservations')
    spec['training']['max_steps'] = None
    spec['training']['paired_rng'] = 'sha256(seed,step,domain); source/window, latent, condition and condition-mode domains independent'
    spec['required_before_new_immutable_launch_bundle'] = [
        'Committed complete 100-source Phase R audit and CODEC_G2_ALLOWED analysis',
        'Hash-verified original stored train-latent calibration and same sigma for both arms',
        'Complete train-only audio/EC cache, first-seen decoded identities and original shard LFS verification',
        'Pinned paired-worker synthetic remote runtime PASS and exact source/model hashes',
        'Both immutable matched plans: same provenance, loss, examples, optimizer updates and allocated T4 session budgets',
        'Measured complete-session envelope including checkpoint I/O, actual allocation and fresh quota',
        'Each arm cumulative allocation <=8 T4-hours; fixed final steps must fit without wall-time early selection',
        'Pinned full-dev evaluator and independent F0.1 gates; FGD additionally requires F0.2',
    ]
    try:
        worker(spec)
    except RuntimeError as exc:
        assert str(exc).startswith('F0 remains gated:')
        guards.append(dict(arm=arm, status='REFUSED_BEFORE_MODEL_OR_GPU', message=str(exc)))
    else:
        raise AssertionError('Unbound template bypassed a prerequisite')
    path = dest/(arm.lower()+'-template.json')
    with path.open('x') as stream:
        json.dump(spec, stream, indent=2)
    specs.append(dict(path=str(path), sha256=sha(path)))
for path in (Path(__file__), Path('.qa/v21/scripts/build_paired_oracle_worker_v22.py')):
    shutil.copyfile(path, dest/path.name)
receipt = dict(utc=utc(), status='PREPARED_PAIRED_F0_TEMPLATES_NOT_LAUNCH_READY', tests=19,
    source_hashes={name:sha(path) for name,path in files.items()}, templates=specs,
    test_log_sha256=sha(dest/'tests.log'), guards=guards,
    training_jobs=0, scientific_metric_calls=0, new_audio_bytes=0, gpu_hours=0,
    pending=['complete registered Phase R', 'paired remote runtime', 'real caches/calibration',
             'measured GPU feasibility and fresh quota', 'DFT render/scoring/gate integration'])
with (dest/'receipt.json').open('x') as stream:
    json.dump(receipt, stream, indent=2)
with Path('docs/v22/DFT_DESIGN.md').open('a') as stream:
    stream.write('\n## '+receipt['utc']+' — paired F0 template preparation\n\n'
        'The preserved v21 worker is extended in a new version for FGD and DFT. Source/window choice and latent noise use independent step-addressed RNG domains, so FGD condition augmentation cannot change DFT noise or data order. Both arms must bind the same seed, optimizer, loss, fixed number of updates, provenance and allocated T4 session budget. All allocated devices and previous arm attempts count toward the eight-hour per-arm cap. Measured bounds include checkpoint I/O, and a partial final step schedule cannot become a completed pilot. DFT receives only the noisy latent; C stays the training target.\n\n'
        'Nineteen local synthetic tests pass, and both unbound templates refuse before model/GPU use. Evidence: `'+str(dest/'receipt.json')+'`. This is preparation only; remote paired runtime, actual cache/calibration/feasibility bindings, full DFT evaluation and the Phase R gate remain required. Original v21 bundles are unchanged.\n')
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+receipt['utc']+' — paired training preparation\n\n'
        '| Item | State | Evidence |\n|---|---|---|\n'
        '| Paired FGD/DFT oracle worker, RNG and 8 T4-h per-arm budget contracts | DONE locally, real bindings pending | `'+str(dest/'receipt.json')+'`; 19 synthetic tests |\n'
        '| F0 FGD / DFT quality, F1 and F2 | NOT STARTED | Complete registered Phase R still gates actual training |\n')
progress('RESULT v22/paired F0 preparation: 19 local contracts PASS; each unbound template refused before model/GPU use. No training or scientific metric. Evidence='+str(dest/'receipt.json'))
checkpoint('v22 prepare matched FGD DFT oracle templates',
    'Collect original DFT CPU bootstrap; monitor/collect extension scorers. Prepare independent DFT evaluation and paired runtime while Phase R gates training.',
    [dest, 'src/sonic_panel/paired_decoder_training.py', 'tests/v22/test_paired_decoder_training.py',
     'docs/v22/DFT_DESIGN.md', 'docs/v22/RECONCILE_v22.md'])
print(json.dumps(dict(status=receipt['status'], tests=19, receipt=str(dest/'receipt.json'))), flush=True)
