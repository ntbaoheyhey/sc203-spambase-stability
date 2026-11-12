"""Package new report/resume contracts for Kaggle; no local test execution."""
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

docs = reenter()
dest = BASE.parent / 'v23/pareto-resume-contracts-v1'
name = 'blend-plan-resume-check-v23'
assert not dest.exists() and not (BASE / name).exists()
parent = BASE / 'blend-plan-exact-small-v23'
meta = read(parent / 'spec.json')
text = Path(meta['script']).read_text()
assert sha(meta['script']) == meta['script_sha256']
encoded, = [n.args[0].value for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert payload['spec'] == read(parent / 'inputs.json')
assert read(parent / 'collected/exact-launch-contracts/result.json')['tests'] == 34
progress('PRE-STEP v23/Pareto resume certificate: authority=5c one post-metric recovery/W.6; duplicate check=original partial owners preserved, new contract identity absent; account=lquangnhtt/CPU/GPU=0 planned. Six new synthetic tests plus 34 previous contracts run only on Kaggle. Preserve all numerical functions, request ownership and sealed values.')
dest.mkdir(parents=True)
files = {}
for target, body in payload['files'].items():
    p = dest / 'package' / target
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(body)
    files[target] = str(p)
changes = read(BASE.parent / 'v23/exact-pareto-launch-preparation-v1/receipt.json')['changes']
for target in ('sonic_panel/blend_parallel_score.py', 'sonic_panel/f0_pq_execution.py'):
    source = Path('src') / target
    before = source.read_text()
    change = next(item for item in changes if item['path'] == target)
    assert before.count(change['original_expression']) == 1
    after = before.replace(change['original_expression'], change['new_expression'])
    def function_body(body, name):
        lines = body.splitlines(keepends=True)
        node, = [n for n in ast.parse(body).body if isinstance(n, ast.FunctionDef) and n.name == name]
        return ''.join(lines[node.lineno - 1:node.end_lineno])
    for fn in (('validate_assignment', 'execute_one') if 'blend_parallel' in target else ('validate_assignment',)):
        assert function_body(payload['files'][target], fn) == function_body(after, fn)
    Path(files[target]).write_text(after)
for target, source in [('sonic_panel/pareto_resume.py', 'src/sonic_panel/pareto_resume.py'),
                       ('test_pareto_resume.py', 'tests/v23/test_pareto_resume.py')]:
    p = dest / 'package' / target
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, p)
    files[target] = str(p)
worker = Path(files['exact_pareto_launch_worker.py'])
body = worker.read_text()
assert "'test_pareto_exact_mount']" in body and 'result.testsRun==34' in body
worker.write_text(body.replace("'test_pareto_exact_mount']", "'test_pareto_exact_mount','test_pareto_resume']").replace('result.testsRun==34', 'result.testsRun==40'))
spec = copy.deepcopy(payload['spec'])
for field in ('orchestration_sources', 'pq_execution_sources'):
    for target in spec[field]:
        spec[field][target] = sha(files[target])
    spec[field]['sonic_panel/pareto_resume.py'] = sha(files['sonic_panel/pareto_resume.py'])
spec['all_source_hashes'] = {target: sha(path) for target, path in files.items()}
entry = 'import time\nstarted=time.monotonic()\nfrom exact_pareto_launch_worker import main\nmain(bundle["spec"],started)'
folder = pack(name, meta['account'], files, entry, spec, timeout=3600,
              datasets=meta['datasets'], kernels=meta['kernels'])
new_meta = read(folder / 'spec.json')
new_meta.update(ref=meta['account'] + '/sc203-v23-resume-contracts', title='SC203 v23 resume contracts')
(folder / 'spec.json').write_text(json.dumps(new_meta, indent=2) + '\n')
receipt = dict(utc=utc(), status='PREPARED_POSTMETRIC_RESUME_CONTRACTS', documents=docs,
               folder=str(folder), source_hashes=spec['all_source_hashes'], expected_tests=40,
               numerical_function_changes=0, local_tests=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + utc() + ' — post-metric Pareto continuation\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R, W.1 replay, W.2 private cache, W.3 research/contracts | DONE | Retain original committed receipts. |\n'
        '| Matched 77-step CPU F0 pair and all 38 score collections | DONE | No metric repeated. |\n'
        '| Independent F0 gate analyses | IN PROGRESS | Preserve original active jobs. |\n'
        '| Pareto scoring | IN PROGRESS | Both latest exact scorers completed one request, then failed on missing owned/ report directory; original seals are preserved. |\n'
        '| Directory fix and missing-only recovery | IN PROGRESS | `' + str(dest / 'receipt.json') + '`; 40 Kaggle contracts prepared. One post-metric recovery per failed owner, never replay its completed request. |\n'
        '| G-F1, robustness, F2 | NOT STARTED | Original independent stage gates remain binding. |\n\n'
        'The aajayagh owner-02 access check was PARKED, so no submission is authorized by that stale STATE next-action line. No amendment is re-recorded. All compute/tests stay on Kaggle.\n')
progress('RESULT v23/Pareto resume certificate prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare missing-only Pareto resume contracts',
           'Verify private inputs and submit the unique 40-test certificate. Preserve the two partial metrics and original F0 gate jobs; no scorer recovery until certificate passes.',
           [dest / 'receipt.json', dest / Path(__file__).name, folder,
            'src/sonic_panel/pareto_resume.py', 'src/sonic_panel/blend_parallel_score.py',
            'src/sonic_panel/f0_pq_execution.py', 'tests/v23/test_pareto_resume.py', 'docs/v23/RECONCILE_v23.md'])
print(json.dumps(receipt), flush=True)
