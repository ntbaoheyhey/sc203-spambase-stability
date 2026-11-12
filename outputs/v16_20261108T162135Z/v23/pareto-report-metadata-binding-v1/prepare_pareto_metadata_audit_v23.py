"""Bind a Kaggle-only full-support metadata/seal audit to existing certificates."""
import base64
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
folder = jobs / 'blend-plan-report-metadata-v23'
dest = base / 'v23/pareto-report-metadata-binding-v1'
assert not folder.exists() and not dest.exists()

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

progress('PRE-STEP v23/full Pareto metadata audit binding: authority=D-0/V change2/W.6/5b; duplicate check=original 8-test and 11-test certificates collected, no report-metadata job or intent, retained original F0 gates and frozen request plans; account=lquangnhtt/CPU/GPU=0. Code orchestration only on Mac; all support/seal processing executes on Kaggle. No metric, bootstrap, audio download or prior analysis repeated.')
source = jobs / 'blend-plan-joint-r2-v23'
meta = read(pin(source / 'spec.json')['path'])
original_pin = pin(source / 'inputs.json')
original = read(original_pin['path'])
script = Path(pin(meta['script'])['path']).read_text()
assert sha(meta['script']) == meta['script_sha256']
cert = pin(jobs / 'blend-plan-report-inputs-v23/collected-summary/report-input-contracts/result.json')
proof = read(cert['path'])
assert proof['status'] == 'PASS_PARETO_REPORT_INPUTS' and proof['tests'] == 8
assert proof['errors'] == proof['failures'] == 0
seal_cert = pin(jobs / 'blend-plan-resume-audit-v23/collected/resume-report-contracts/result.json')
seal_proof = read(seal_cert['path'])
assert seal_proof['status'] == 'PASS_RESUMED_PARETO_REPORT' and seal_proof['tests'] == 11
assert seal_proof['errors'] == seal_proof['failures'] == 0
plan_result = read(pin(source / 'collected-summary/joint-request-plan/result.json')['path'])
assert plan_result['status'] == 'COMPLETE_JOINT_REQUEST_PLAN'
identity = read(pin(source / 'submission.json')['path'])
assert identity['version'] == 1
plan_ref = identity['ref'].removeprefix('/code/')
plans = {name: plan_result['outputs'][name] for name in
         ('freeze.json', 'request-plan.json', 'f0-pq-plan.json', 'existing-seals.json')}
files = {}
for target, path in [
    ('sonic_panel/pareto_report_inputs.py', 'src/sonic_panel/pareto_report_inputs.py'),
    ('sonic_panel/pareto_seal_report.py', 'src/sonic_panel/pareto_seal_report.py'),
    ('sonic_panel/blend_request_plan.py', 'src/sonic_panel/blend_request_plan.py'),
    ('sonic_panel/blend_frontier.py', 'src/sonic_panel/blend_frontier.py'),
    ('pareto_report_manifest_worker_v23.py', '.qa/v21/scripts/pareto_report_manifest_worker_v23.py'),
    (cert['path'], cert['path']), (seal_cert['path'], seal_cert['path']),
]:
    files[target] = Path(path).read_text()
for target in ('sonic_panel/pareto_report_inputs.py', 'sonic_panel/blend_request_plan.py'):
    assert hashlib.sha256(files[target].encode()).hexdigest() == proof['source_hashes'][target]
for target in ('sonic_panel/pareto_seal_report.py', 'sonic_panel/blend_frontier.py'):
    assert hashlib.sha256(files[target].encode()).hexdigest() == seal_proof['source_hashes'][target]
spec = dict(account=meta['account'], input_certificate=cert, seal_certificate=seal_cert,
            source_hashes={name: hashlib.sha256(body.encode()).hexdigest() for name, body in files.items()},
            original_input=original_pin, original_payload_sha256=meta['payload_sha256'],
            plan_ref=plan_ref, plans=plans,
            purpose='Exact complete source/variant/alpha metadata and original seal audit only; no statistics')
extra = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode())).decode()
loader = script[:script.index('for name,source in bundle["files"].items():')]
# The existing three byte-transport fragments are tiny and owner-local. Reuse
# their exact payload and certificates; no baseline score or plan is rebuilt.
code = loader + '\nimport zlib\n' + '\n'.join([
    'original=bundle["spec"]',
    'extra=json.loads(zlib.decompress(base64.b64decode(' + repr(extra) + ')))',
    'for name,source in dict(bundle["files"],**extra["files"]).items():',
    ' p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)',
    'sys.path.insert(0,str(Path.cwd()))',
    'from offline_bootstrap_worker import main as bootstrap',
    'bootstrap(original["offline_bootstrap"])',
    'from pareto_report_manifest_worker_v23 import main',
    'main(extra["spec"],original)',
]) + '\n'
compile(code, 'pareto-metadata-audit', 'exec')
assert len(code.encode()) < 1_000_000
assert not any(r['ref'] == meta['account'] + '/sc203-v23-report-metadata' for r in read(jobs / 'kaggle-runs.json')['runs'])
folder.mkdir()
dest.mkdir()
(folder / 'run.py').write_text(code)
(folder / 'inputs.json').write_text(json.dumps(spec, indent=2) + '\n')
metadata = dict(account=meta['account'], ref=meta['account'] + '/sc203-v23-report-metadata',
                title='SC203 v23 report metadata', script=str(folder / 'run.py'),
                script_sha256=sha(folder / 'run.py'), gpu=False, timeout_s=7200,
                datasets=meta['datasets'], kernels=[*meta['kernels'], plan_ref],
                payload_sha256=meta['payload_sha256'])
(folder / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
receipt = dict(utc=utc(), status='PREPARED_COMPLETE_PARETO_METADATA_AUDIT', documents=docs,
               folder=str(folder), input_certificate=cert, seal_certificate=seal_cert,
               original_input=original_pin, code_bytes=len(code.encode()),
               metric_calls=0, statistical_calls=0, local_tests=0, gpu_hours=0,
               scientific_changes=0, original_gates_preserved=True)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/pareto_report_manifest_worker_v23.py', dest / 'pareto_report_manifest_worker_v23.py')
report = Path('docs/v23/PARETO_REPORT_STATUS.md')
with report.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — input contracts passed; exact metadata audit prepared\n\n'
        'The original Kaggle input certificate is PASS, eight tests and zero errors/failures. '
        'The original resumed seal-report certificate is PASS, eleven tests and zero errors/failures. '
        'A unique CPU metadata audit is prepared using the unchanged original payload and frozen plans. '
        'It must establish all 64 sources, 448 variants and 6,720 cells before the remaining original '
        'F0/new-owner raw seals can feed the registered Pareto report. No scientific verdict or statistic '
        'is produced by this preparation. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## ' + receipt['utc'] + ' — collected certificates and report continuation\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R; W.1 replay; W.2 cache; W.3 review/contracts | DONE | Original committed receipts retained. |\n'
        '| Matched CPU F0 training/rendering and 38 scores | DONE | Original pair and score seals retained. |\n'
        '| Original independent F0 gates | IN PROGRESS | Both original jobs remain active in latest serialized poll. |\n'
        '| Pareto input/seal report contracts | DONE | Original Kaggle certificates PASS 8/8 and 11/11, hashes in receipt. |\n'
        '| Complete Pareto metadata/raw-seal audit and report | IN PROGRESS | Unique metadata audit prepared; frozen owners retained. |\n'
        '| F1, ablations, robustness, F2 | NOT STARTED / GATED | Unchanged independent scientific prerequisites. |\n'
        '| W.4-W.6 operations | IN PROGRESS | Kaggle-only compute, Mac orchestration and small metadata. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. No authorization or scientific result repeated.\n')
progress('RESULT v23/Pareto metadata audit prepared after original 8/8 and 11/11 certificates; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind complete Pareto metadata audit from certified inputs',
           'Verify private inputs and first-submit the unique metadata audit; preserve both F0 gates and active Pareto owners. Resolve recorded private-access/capacity deferrals without duplicate requests.',
           [folder, dest, report, reconcile])
print(json.dumps(dict(status=receipt['status'], folder=str(folder), code_bytes=receipt['code_bytes'])), flush=True)
