"""Prepare exact private readers for the already submitted F0 score owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-gate-private-plan-v1'
assert not dest.exists()
assert not Path('STOP').exists()
progress('PRE-STEP v23/F0 final gate private-input preparation: authority=section 2/W.6/5b and existing private SC203 sharing; duplicate check=original 38 unique scorer submissions and absent gate access plan; accounts=original FGD/DFT gate consumers/CPU/GPU=0. Prepare only exact private Viewer recipients; no permission write, metric call or numerical aggregation.')
pins, jobs = {}, []

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    value = dict(path=str(path), sha256=sha(path))
    pins[str(path)] = value['sha256']
    return value

for arm, first_name in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    first = base / 'v20b' / first_name
    first_spec = read(pin(first / 'spec.json')['path'])
    first_inputs = read(pin(first / 'inputs.json')['path'])
    target = first_spec['account']
    refs, identities, sources, sample_ids = [], [], set(), set()
    for index in range(1, 20):
        folder = first if index == 1 else base / 'v20b' / (arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')
        spec = read(pin(folder / 'spec.json')['path'])
        inputs = read(pin(folder / 'inputs.json')['path'])
        identity_pin = pin(folder / 'submission.json')
        identity = read(identity_pin['path'])
        assert identity['kernel_id'] and identity['version'] == 1 and not identity['error']
        assert identity['ref'].removeprefix('/code/') == spec['ref']
        assert inputs['arm'] == arm and inputs['partition_index'] == index
        assert inputs['checkpoint'] == first_inputs['checkpoint']
        assert inputs['manifest'] == first_inputs['manifest']
        owned_sources = {r['source_id'] for r in inputs['rows']}
        owned_ids = {r['id'] for r in inputs['rows']}
        assert not sources.intersection(owned_sources) and not sample_ids.intersection(owned_ids)
        assert all(r['official_split'] == 'train' and r['role'] == 'fgd-dev' for r in inputs['rows'])
        sources.update(owned_sources)
        sample_ids.update(owned_ids)
        refs.append(spec['ref'])
        identities.append(identity_pin)
    assert len(sources) == 64 and len(sample_ids) == 448
    refs.append(first_inputs['training_owner_ref'])
    assert len(refs) == len(set(refs)) == 20
    jobs.append(dict(account=target, arm=arm, folder=str(base / 'v20b' / (arm.lower() + '-f0-gate-v23')),
                     source_refs=[ref for ref in refs if ref.split('/')[0] != target],
                     all_input_refs=refs, datasets=first_spec['datasets'], original_submissions=identities))

dest.mkdir(parents=True)
plan = dict(jobs=jobs, private_only=True, metric_calls=0, scientific_gate_changes=0,
            purpose='Original full-support F0 gate input access only; no job is submitted by this plan.')
(dest / 'access-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
verifier = Path('.qa/v21/scripts/verify_prepared_inputs_r2_v23.py').read_text()
old_guard = "('-f0-score-' in folder.name or folder.name == 'encoder-x-cost-v23')"
assert old_guard in verifier
verifier = verifier.replace(old_guard, "folder.name in {'fgd-f0-gate-v23', 'dft-f0-gate-v23'}")
verifier = verifier.replace('final-score-access', 'final-gate-access').replace('PRIVATE_SCORE_INPUTS_VERIFIED', 'PRIVATE_GATE_INPUTS_VERIFIED')
verifier = verifier.replace('PARKED_SCORE_INPUT_ACCESS', 'PARKED_GATE_INPUT_ACCESS')
verifier = verifier.replace('F0 scorer', 'F0 gate').replace('this unique scorer', 'this unique gate')
verifier_path = Path('.qa/v21/scripts/verify_final_gate_inputs_v23.py')
assert not verifier_path.exists()
verifier_path.write_text(verifier)
subprocess.run(['python3', '-m', 'py_compile', str(verifier_path)], check=True)
shutil.copyfile(verifier_path, dest / verifier_path.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), status='PREPARED_EXACT_ORIGINAL_GATE_PRIVATE_PLAN', documents=documents,
              original_pins=pins, plan=dict(path=str(dest / 'access-plan.json'), sha256=sha(dest / 'access-plan.json')),
              source_owners=38, sources_per_arm=64, permission_writes=0, metric_calls=0, gpu_hours=0,
              gate_verdict=None, verifier_sha256=sha(verifier_path))
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
progress('RESULT v23/F0 gate access plan prepared: 38 original scorers retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare exact private F0 gate inputs',
           'Finish original score collections; apply only missing exact private Viewer grants, then verify mounted inputs before each unique full-support Kaggle gate. Preserve every seal and locked threshold.', [dest])
print(json.dumps(dict(status=record['status'], plan=str(dest / 'access-plan.json'))), flush=True)
