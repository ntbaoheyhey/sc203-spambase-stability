"""Preserve gate preparation while routing exact diagnosed score recoveries."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
original = base / 'v23/f0-full-gate-transport-v1/prepare_final_gate_v23.py'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(original)]) == original.read_bytes()
dest = base / 'v23/f0-gate-owner-routing-v1'
assert not dest.exists()
progress('PRE-STEP v23/F0 gate owner routing: authority=section 2/W.6/5b/fix-1; duplicate check=original gate preparation is unsubmitted, recovered first score owners have unique committed identities; account=none/GPU=0. Fix only exact owner paths; unchanged full-support audit, statistical code and thresholds. No local test/statistic/metric or new job.')
routes = {'FGD': 'fgd-f0-score-01-temp-v23', 'DFT': 'dft-f0-score-01-r1-v23'}
pins = {}
for arm, name in routes.items():
    folder = base / 'v20b' / name
    for filename in ('spec.json', 'inputs.json', 'submission.json', 'submission-result.json'):
        p = folder / filename
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
        pins[str(p)] = sha(p)
    inputs = read(folder / 'inputs.json')
    identity = read(folder / 'submission.json')
    assert inputs['arm'] == arm and inputs['partition_index'] == 1
    assert identity['version'] == 1 and identity['kernel_id'] > 0
    assert read(folder / 'submission-result.json')['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
source = original.read_text()
old_first = "    first = BASE / (arm.lower() + '-f0-score-01-v23')"
new_first = "    first = BASE / {'FGD': 'fgd-f0-score-01-temp-v23', 'DFT': 'dft-f0-score-01-r1-v23'}[arm]"
old_folder = "        folder = BASE / (arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')"
new_folder = "        folder = first if index == 1 else BASE / (arm.lower() + '-f0-score-' + format(index, '02d') + '-v23')"
assert source.count(old_first) == source.count(old_folder) == 1
updated = source.replace(old_first, new_first).replace(old_folder, new_folder)
assert updated.replace(new_first, old_first).replace(new_folder, old_folder) == source
target = Path('.qa/v21/scripts/prepare_final_gate_recovered_v23.py')
assert not target.exists()
target.write_text(updated)
subprocess.run(['python3', '-m', 'py_compile', str(target)], check=True)
dest.mkdir(parents=True)
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), status='PREPARED_EXACT_RECOVERY_OWNER_ROUTES', documents=documents,
              original=dict(path=str(original), sha256=sha(original)), routes=routes,
              original_identity_hashes=pins, updated=dict(path=str(dest / target.name), sha256=sha(target)),
              only_two_path_expressions_changed=True, scientific_gate_changes=0,
              local_tests=0, statistical_calls=0, metric_calls=0, submissions=0,
              prerequisites='All nineteen complete score collections and original full seal audit per arm; no partial verdict')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + utc() + ' — exact recovered scorer routing\n\n'
                 'Full-support gate preparation now names the committed FGD temporary-parent owner and DFT first recovery for partition 1. Other partitions retain their original names. This changes two path expressions only; numerical modules, all nineteen-partition checks, seal verification and thresholds are unchanged. Gates remain NOT STARTED. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/F0 recovered owner paths prepared; original gate preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 route full F0 gate to original recovered score owners',
           'Collect original full-dev render/score results, then use prepare_final_gate_recovered_v23.py only after all nineteen complete score collections per arm; continue Pareto and pinned encoder-X cost. No partial gate verdict.',
           [dest, doc])
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
