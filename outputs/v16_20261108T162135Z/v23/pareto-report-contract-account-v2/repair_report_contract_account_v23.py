"""Preserve unsubmitted v1 and bind the effective bootstrap identity correctly."""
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
original = BASE / 'blend-plan-report-check-v23'
dest = BASE.parent / 'v23/pareto-report-contract-account-v2'
assert not dest.exists()
assert not (original / 'submission-intent.json').exists()
assert not (original / 'submission.json').exists()
meta, spec = read(original / 'spec.json'), read(original / 'inputs.json')
for path in [original / 'spec.json', original / 'inputs.json', Path(meta['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
progress('PRE-STEP v23/report contract bootstrap account correction: authority=W.6/5b/fix-1; duplicate check=original contract bundle has no submission or intent; account=mnhcutephoomaique/CPU/GPU=0. Static review found the worker reads offline_bootstrap.account, while v1 changed only target_account. Preserve v1 and prepare a distinct corrected bundle; no local test or remote recovery.')
tree = ast.parse(Path(meta['script']).read_text())
encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == spec
dest.mkdir(parents=True)
files = {}
for name, content in payload['files'].items():
    path = dest / 'package' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    files[name] = str(path)
assert "target_account=spec['account']" in payload['files']['offline_bootstrap_worker.py']
before = dict(spec['offline_bootstrap'])
spec['offline_bootstrap']['account'] = spec['account']
spec['offline_bootstrap']['target_account'] = spec['account']
assert spec['account'] == meta['account'] == 'mnhcutephoomaique'
entry = 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom pareto_report_contracts import main\nmain(bundle["spec"])'
folder = pack('blend-plan-report-check-v2-v23', spec['account'], files, entry, spec,
              timeout=meta['timeout_s'], datasets=meta['datasets'], kernels=meta['kernels'])
record = dict(utc=utc(), status='PREPARED_EFFECTIVE_BOOTSTRAP_ACCOUNT_CORRECTION', documents=documents,
    original_folder=str(original), original_spec_sha256=sha(original / 'spec.json'),
    original_script_sha256=meta['script_sha256'], original_unsubmitted=True,
    folder=str(folder), before=before, after=spec['offline_bootstrap'],
    tests_expected=9, unchanged_source_hashes=spec['report_sources'],
    local_tests=0, new_jobs=0, scientific_changes=0, remote_recoveries_consumed=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — unsubmitted report bootstrap identity corrected\n\n'
        'Static review found that the original nine-test report bundle changed target_account, but the pinned bootstrap reads account. '
        'The unsubmitted v1 remains intact; v2 binds both to the existing mnhcutephoomaique owner. '
        'All report, numerical and test sources are byte-identical. No tests or scientific calls ran on the Mac, '
        'and no remote recovery was used. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/report account correction prepared, original unsubmitted v1 retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 correct unsubmitted report bootstrap account',
    'Verify private inputs and submit only blend-plan-report-check-v2-v23 when mnhcutephoomaique has a free CPU slot; original v1 is superseded and must remain unsubmitted. Preserve active frozen scorer dispatcher and F0 gates.',
    [dest / 'receipt.json', dest / Path(__file__).name, folder, doc])
print(json.dumps(record), flush=True)
