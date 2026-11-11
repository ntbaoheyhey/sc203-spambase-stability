"""Repair the diagnosed receipt-field mismatch without changing scientific data."""
import ast
import base64
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    old = BASE / 'blend-sparse-check-v22'
    dest = BASE.parent / 'v22/blend-sparse-bootstrap-recovery-v2'
    target = BASE / 'blend-sparse-r1-v22'
    assert not dest.exists() and not target.exists()
    assert read(old / 'latest-status.json')['status'] == 'ERROR'
    old_spec = read(old / 'spec.json')
    assert subprocess.check_output(['git', 'show', 'HEAD:' + old_spec['script']]) == Path(old_spec['script']).read_bytes()
    log = (old / 'collected/kernel.redacted.log').read_text()
    assert "KeyError: 'account'" in log and 'PASS_OFFLINE_PINNED_BOOTSTRAP' in log
    observed = read(old / 'collected/offline-bootstrap/result.json')
    spec = copy.deepcopy(read(old / 'inputs.json'))
    expected = read(spec['runtime_bootstrap']['path'])
    assert sha(spec['runtime_bootstrap']['path']) == spec['runtime_bootstrap']['sha256']
    progress('PRE-STEP v22/sparse bootstrap diagnosed recovery: authority=v22 section 5c pre-metric infrastructure recovery and 5e; duplicate check=original ERROR identity preserved, first recovery absent, active original collector retained; account=lquangnhtt CPU/GPU=0. Original log proves KeyError account after successful pinned bootstrap. Preserve all numerical/seal code and bind the actual target_account schema, with actual receipt regression checks before any new submission.')
    dest.mkdir(parents=True)
    (dest / 'original-kernel.redacted.log').write_text(log)
    (dest / 'original-offline-bootstrap.json').write_bytes((old / 'collected/offline-bootstrap/result.json').read_bytes())
    tree = ast.parse(Path(old_spec['script']).read_text())
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == spec
    files = {}
    for name, content in payload['files'].items():
        path = dest / 'package' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        files[name] = str(path)
    worker = Path(files['blend_sparse_bootstrap_v22.py'])
    source = worker.read_text()
    old_line = "    assert runtime['account'] == spec['account'] == 'lquangnhtt'\n    assert runtime['runtime'] == expected['runtime']"
    assert source.count(old_line) == 1
    function = '''def validate_bootstrap(runtime, expected, account):
    assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert runtime['target_account'] == account == 'lquangnhtt'
    assert runtime['runtime'] == expected['runtime']


'''
    source = source.replace('def main(spec, session_started):', function + 'def main(spec, session_started):', 1)
    source = source.replace(old_line, "    validate_bootstrap(runtime, expected, spec['account'])", 1)
    draft = Path('.qa/v21/scripts/blend_sparse_bootstrap_r1_v22.py')
    draft.write_text(source)
    subprocess.run(['python3', '-m', 'py_compile', str(draft)], check=True)
    scope = {}
    exec(compile(source, str(draft), 'exec'), scope)
    validate = scope['validate_bootstrap']
    validate(observed, expected, spec['account'])
    rejected = []
    for field, value in [('target_account', 'unapproved'), ('status', 'ERROR'), ('runtime', {})]:
        changed = copy.deepcopy(observed)
        changed[field] = value
        try:
            validate(changed, expected, spec['account'])
        except AssertionError:
            rejected.append(field)
        else:
            raise AssertionError('Changed bootstrap accepted: ' + field)
    assert len(rejected) == 3
    worker.write_text(source)
    spec['sparse_source_hashes'][worker.name] = sha(worker)
    entry = ('import time\nsession_started=time.monotonic()\n'
        'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
        'from blend_sparse_bootstrap_v22 import main\nmain(bundle["spec"],session_started)')
    folder = pack(target.name, spec['account'], files, entry, spec,
        timeout=old_spec['timeout_s'], datasets=old_spec['datasets'], kernels=old_spec['kernels'])
    record = dict(utc=utc(), status='PREPARED_SPARSE_BOOTSTRAP_SCHEMA_RECOVERY', folder=str(folder),
        original_identity=pin(old / 'submission.json'), original_log=pin(dest / 'original-kernel.redacted.log'),
        original_bootstrap=pin(dest / 'original-offline-bootstrap.json'), runtime_bootstrap=spec['runtime_bootstrap'],
        diagnosis='Original worker expected account; the successful offline runtime receipt uses target_account.',
        remedy='Validate target_account against the explicit job account; preserve runtime equality to the prior certification from mnhcutephoomaique and every original sparse seal.',
        local_tooling_deviation='The first local regression check correctly rejected an added cross-account equality assumption. The pinned prior certification was on mnhcutephoomaique; validate current account separately from runtime equality. No remote recovery occurred.',
        actual_receipt_checks=4, changed_fields_rejected=rejected, original_sparse_tests_unchanged=12,
        original_sparse_owner=spec['original_sparse_owner'], original_sparse_audit=spec['original_sparse_audit'],
        remote_attempts=1, remote_recoveries_submitted=0, model_calls=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + utc() + ' — sparse blend bootstrap schema diagnosis\n\n- Item: original CPU certification ERROR after successful offline bootstrap, before metadata reconstruction or metrics.\n- Evidence: `' + str(dest / 'receipt.json') + '`, preserved original traceback and runtime receipt.\n- Attempts: one original; zero recoveries submitted.\n- Next alternative: unique CPU recovery using target_account; actual receipt passes and three altered receipt cases fail; original twelve sparse-seal tests remain.\n- User decision: none within the pre-metric recovery scope; no numerical, runtime, data or gate change.\n')
    progress('RESULT v22/sparse bootstrap recovery prepared; four actual-schema checks PASS; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 repair sparse bootstrap receipt schema', 'Submit the unique sparse CPU recovery once; diagnose rejected full-cache submission without replaying it. Preserve original collector and sealed metrics.', [dest, folder, 'docs/v21/BLOCKED.md'])
    print(json.dumps(dict(folder=str(folder), diagnosis=record['diagnosis'])), flush=True)


if __name__ == '__main__':
    main()
