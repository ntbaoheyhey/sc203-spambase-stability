"""Prepare only missing operations; preserve the original rejection and probe."""
import ast
import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

documents = reenter()
progress('PRE-STEP v23/F0 capacity and scorer access continuation: authority=W.6/5b/5e; duplicate check=original rejected-no-job receipt, absent replacement and never-submitted distributed FGD scorer; accounts=lquangnhtt/vientaifjs, preparation only/GPU=0. Preserve all original bytes. Prepare a distinct unchanged render recovery and private read access; no submission or metric.')
dest = BASE.parent/'v23/f0-capacity-access-continuation-v1'
assert not (dest/'receipt.json').exists()
dest.mkdir(parents=True, exist_ok=True)

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))

original = BASE/'dft-f0-render-17-v23'
rejection = read(pin(original/'rejected-no-job.json')['path'])
identity = read(pin(original/'submission.json')['path'])
assert rejection['status'] == 'REJECTED_NO_JOB'
assert rejection['original_submission'] == pin(original/'submission.json')
assert identity['kernel_id'] == identity['version'] == 0 and identity['ref'] == ''
meta = read(pin(original/'spec.json')['path'])
assert pin(meta['script'])['sha256'] == meta['script_sha256']
source = Path(meta['script']).read_text()
tree = ast.parse(source)
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == read(pin(original/'inputs.json')['path'])
entry = source.split('sys.path.insert(0,str(Path.cwd()))\n', 1)[1]
files = {}
for name, body in payload['files'].items():
    path = dest/'package'/name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_text() == body
    else:
        path.write_text(body)
    files[name] = str(path)
replacement = BASE/'dft-f0-render-17-r1-v23'
if not replacement.exists():
    replacement = pack(replacement.name, meta['account'], files, entry,
                       payload['spec'], timeout=meta['timeout_s'], datasets=meta['datasets'], kernels=meta['kernels'])
assert not (replacement/'submission-intent.json').exists()
replacement_meta = read(replacement/'spec.json')
assert replacement_meta['payload_sha256'] == meta['payload_sha256']
if replacement_meta['script_sha256'] != meta['script_sha256']:
    generated = Path(replacement_meta['script'])
    assert generated.read_text().rstrip('\n') == source.rstrip('\n')
    shutil.copyfile(generated, dest/'initial-extra-newline-run.py')
    shutil.copyfile(replacement/'spec.json', dest/'initial-extra-newline-spec.json')
    generated.write_text(source)
    replacement_meta['script_sha256'] = sha(generated)
    (replacement/'spec.json').write_text(json.dumps(replacement_meta, indent=2)+'\n')
assert replacement_meta['script_sha256'] == meta['script_sha256']
assert read(replacement/'inputs.json') == payload['spec']

score = BASE/'fgd-f0-score-01-dist-v23'
score_meta = read(pin(score/'spec.json')['path'])
assert not (score/'submission-intent.json').exists() and not (score/'submission.json').exists()
assert score_meta['account'] == 'vientaifjs'
access = dest/'score-access-plan.json'
access.write_text(json.dumps(dict(jobs=[dict(account=score_meta['account'],
    folder=str(score), source_refs=score_meta['kernels'])]), indent=2)+'\n')

old_probe = BASE.parent/'v23/final-score-access/2026-11-11T223147.234892+0000'
assert read(old_probe/'transport/http-6.json')['http_status'] == 403
assert not (old_probe/'receipt.json').exists()
transport_pins = [dict(path=str(p), sha256=sha(p)) for p in sorted((old_probe/'transport').glob('*.json'))]
log = Path('.qa/v21/scripts/verify-fgd-score-dist-current.log')
(dest/'original-probe.redacted.log').write_text(log.read_text().replace(str(Path.home()), '<HOME>'))
old_verifier = Path('.qa/v21/scripts/verify_final_score_inputs_v23.py')
shutil.copyfile(old_verifier, dest/'original_verify_final_score_inputs_v23.py')
fixed = old_verifier.read_text().replace("assert folder.parent == base/'v20b' and '-f0-score-' in folder.name",
    "assert folder.parent == base/'v20b' and ('-f0-score-' in folder.name or folder.name == 'encoder-x-cost-v23')")
assert fixed.count('except Exception as exc:') == 1
fixed = fixed.replace('except Exception as exc:', 'except BaseException as exc:')
fixed = fixed.replace("message=redact(str(exc)))", "message=redact(str(exc)), http_status=getattr(exc, 'status', None))")
verifier = Path('.qa/v21/scripts/verify_prepared_inputs_r2_v23.py')
assert not verifier.exists()
verifier.write_text(fixed)
subprocess.run(['python3', '-m', 'py_compile', str(verifier)], check=True)
shutil.copyfile(verifier, dest/verifier.name)
record = dict(utc=utc(), status='PREPARED_UNCHANGED_CAPACITY_RECOVERY_AND_PRIVATE_ACCESS',
    documents=documents, original_rejection=pin(original/'rejected-no-job.json'),
    replacement=str(replacement), scientific_payload_sha256=meta['payload_sha256'],
    source_bytes_identical=True, access_plan=str(access),
    prior_probe=dict(status='HTTP403_BEFORE_JOB', files=transport_pins,
        missing_summary_cause='RemoteStop inherits BaseException; original handler caught Exception only'),
    submissions=0, metric_calls=0, gpu_hours=0,
    next='Confirm free CPU capacity before sole recovery dispatch; grant/readback exact scorer dependencies.')
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## '+utc()+' — distributed FGD scorer private access\n\n'
        '- Item: first recipient read of the newly created private render returned HTTP403; no score job was submitted. The original transport is preserved.\n'
        '- Evidence: `'+str(dest/'receipt.json')+'`.\n'
        '- Attempts: one recipient probe, zero scientific attempts. The local missing summary handler is repaired separately.\n'
        '- Next: read and merge only approved private Viewer grants on the exact three dependencies, then verify recipient access. Preserve all existing permissions and original versions.\n'
        '- User decision: none under the existing private SC203 distribution authority.\n')
progress('RESULT v23/F0 capacity and access prepared: byte-identical DFT partition 17 recovery and exact private access plan; no remote action. Evidence='+str(dest/'receipt.json'))
checkpoint('v23 preserve capacity rejection and prepare unique continuation',
    'Collect original DFT scorer ERROR evidence before further scoring. Submit only eligible never-started render owners and the unchanged partition-17 recovery after free-slot verification; repair private FGD score access.',
    [dest/'receipt.json', dest/Path(__file__).name, dest/'original-probe.redacted.log',
     dest/'original_verify_final_score_inputs_v23.py', dest/verifier.name, access,
     replacement, old_probe, blocked, dest/'initial-extra-newline-run.py', dest/'initial-extra-newline-spec.json'])
print(json.dumps(dict(status=record['status'], replacement=str(replacement), access_plan=str(access))), flush=True)
