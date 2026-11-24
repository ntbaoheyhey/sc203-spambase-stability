"""Recover pre-analysis metadata launcher; preserve all numerical/payload bytes."""
import ast
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
parent = base / 'v20b/blend-plan-report-metadata-v23'
folder = base / 'v20b/blend-plan-report-metadata-r1-v23'
dest = base / 'v23/pareto-metadata-launcher-recovery-v1'
assert not folder.exists() and not dest.exists()

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

meta = read(pin(parent / 'spec.json')['path'])
inputs = pin(parent / 'inputs.json')
identity = pin(parent / 'submission.json')
status = read(pin(parent / 'latest-status.json')['path'])
assert status['status'] == 'ERROR'
source = Path(pin(meta['script'])['path']).read_text()
log = parent / 'polls/stream-2026-11-12T130441.260982+0000/live.redacted.log'
failure = pin(log)
assert "NameError: name 'base64' is not defined" in log.read_text()
assert 'VERIFIED_ORIGINAL_JOINT_PAYLOAD' in log.read_text()
parts, = [ast.literal_eval(n.value) for n in ast.parse(source).body
          if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'parts' for t in n.targets)]
mounts, fragment_pins = {}, []
for part in parts:
    fragment = base / 'v20b' / ('blend-plan-bytes-' + format(part['index'] + 1, '02d') + '-v23')
    fragment_input = read(pin(fragment / 'inputs.json')['path'])
    assert fragment_input == {k: v for k, v in part.items() if k not in ('ref', 'folder')}
    assert part['folder'] == str(fragment)
    fragment_identity = read(pin(fragment / 'submission.json')['path'])
    ref = fragment_identity['ref'].removeprefix('/code/')
    assert ref == part['ref'] and ref in meta['kernels'] and fragment_identity['version'] == 1
    result_pin = pin(fragment / 'collected/joint-payload/result.json')
    result = read(result_pin['path'])
    assert result['status'] == 'COMPLETE_ORIGINAL_JSON_TRANSPORT_FRAGMENT'
    assert all(result[k] == v for k, v in fragment_input.items())
    mounts[part['file_name']] = '/kaggle/input/notebooks/' + ref + '/joint-payload/' + part['file_name']
    fragment_pins.append(result_pin)
assert len(mounts) == 3
progress('PRE-STEP v23/Pareto metadata launcher recovery: authority=W.6/5e pre-metric infrastructure remedy; duplicate check=original ERROR with preserved NameError before worker import, no recovery identity, original numerical payload unchanged; account=lquangnhtt/CPU/GPU=0. Add missing base64 import and replace broad fragment scan with exact original-owner paths, retaining every size/hash/receipt check. No metric, statistics or local tests.')
old = ' matches=list(Path("/kaggle/input").rglob(part["file_name"]))'
assert source.count(old) == 1
replacement = ' matches=[Path(fragment_mounts[part["file_name"]])]\n assert matches[0].is_file() and not matches[0].is_symlink(),"Original fragment mount missing or unsafe"'
code = 'import base64\nfragment_mounts=' + repr(mounts) + '\n' + source.replace(old, replacement)
compile(code, 'metadata-launcher-r1', 'exec')
assert code.split(replacement, 1)[1] == source.split(old, 1)[1]
folder.mkdir()
dest.mkdir()
(folder / 'run.py').write_text(code)
shutil.copyfile(parent / 'inputs.json', folder / 'inputs.json')
metadata = dict(meta, ref=meta['account'] + '/sc203-v23-report-metadata-r1',
                title='SC203 v23 report metadata r1', script=str(folder / 'run.py'))
metadata['script_sha256'] = sha(folder / 'run.py')
(folder / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
assert sha(folder / 'inputs.json') == inputs['sha256']
record = dict(utc=utc(), status='PREPARED_PREANALYSIS_METADATA_RECOVERY', documents=docs,
              original_job=identity, original_failure_log=failure, original_inputs=inputs,
              fragments=fragment_pins, fragment_mounts=mounts, folder=str(folder), recovery_number=1,
              numerical_changes=0, payload_changes=0, metric_calls=0, statistical_calls=0,
              local_tests=0, gpu_hours=0, submitted=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — Pareto metadata launcher pre-analysis failure\n\n'
        '- Item: original metadata job ERROR, missing base64 import after verifying the original payload; the worker and statistical routines were never entered.\n'
        '- Evidence: `' + str(dest / 'receipt.json') + '` binds the original terminal status, diagnostic log and three retained fragment receipts.\n'
        '- Attempts: one original remote infrastructure failure, first distinct recovery prepared.\n'
        '- Remedy: import base64 and use the exact original-owner fragment mount paths, preserving payload and every hash/size check. No metric or bootstrap is repeated.\n'
        '- User decision: none; recovery is within W.6/5e authorization.\n')
progress('RESULT v23/Pareto metadata launcher recovery prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 repair pre-analysis metadata launcher without changing payload',
           'Verify the metadata recovery private inputs, then submit once within available lquangnhtt CPU capacity. Prepare owner-local deferred Pareto scorers; preserve active F0 gates and all sealed results.',
           [folder, dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), folder=str(folder))))
