"""Bind the diagnosed pre-statistic repair without changing original payloads."""
import ast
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
parent = jobs / 'blend-plan-report-metadata-r1-v23'
folder = jobs / 'blend-plan-report-metadata-pcm16-v23'
dest = base / 'v23/pareto-metadata-pcm16-recovery-v1'
assert not folder.exists() and not dest.exists()

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

meta = read(pin(parent / 'spec.json')['path'])
assert read(parent / 'latest-status.json')['status'] == 'ERROR'
failure_path = parent / 'polls/stream-2026-11-12T132627.518694+0000/live.redacted.log'
failure = pin(failure_path)
assert "set(audit['new_request_results'])" in failure_path.read_text()
cert = pin(jobs / 'blend-plan-pcm16-check-v23/collected/pcm16-report-contracts/result.json')
proof = read(cert['path'])
assert proof['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and proof['tests'] == 20
assert proof['errors'] == proof['failures'] == 0
source = Path(pin(meta['script'])['path']).read_text()
encoded, = [n.args[0].value for n in ast.walk(ast.parse(source))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode'
    and isinstance(n.args[0], ast.Constant)]
extra = json.loads(zlib.decompress(base64.b64decode(encoded)))
assert extra['spec'] == read(parent / 'inputs.json')
extra['spec']['input_certificate'] = cert
extra['files'][cert['path']] = Path(cert['path']).read_text()
for target, path in (
    ('sonic_panel/pareto_report_inputs.py', 'src/sonic_panel/pareto_report_inputs.py'),
    ('pareto_report_manifest_worker_v23.py', '.qa/v21/scripts/pareto_report_manifest_worker_v23.py'),
):
    extra['files'][target] = Path(path).read_text()
assert hashlib.sha256(extra['files']['sonic_panel/pareto_report_inputs.py'].encode()).hexdigest() == proof['source_hashes']['sonic_panel/pareto_report_inputs.py']
extra['spec']['source_hashes'] = {name: hashlib.sha256(body.encode()).hexdigest()
                                for name, body in extra['files'].items()}
new_encoded = base64.b64encode(zlib.compress(json.dumps(extra).encode())).decode()
assert source.count(repr(encoded)) == 1
code = source.replace(repr(encoded), repr(new_encoded))
compile(code, 'pcm16-metadata-recovery', 'exec')
assert len(code.encode()) < 1_000_000
progress('PRE-STEP v23/PCM16 metadata recovery binding: authority=W.6/5e; duplicate check=original r1 ERROR before statistics, new identity absent and all original scores/plans unchanged; account=lquangnhtt/CPU/GPU=0. Correct the diagnosed array-versus-file hash binding using the passing 20-test certificate and pinned render receipts. No numerical or scientific changes.')
folder.mkdir()
dest.mkdir()
(folder / 'run.py').write_text(code)
(folder / 'inputs.json').write_text(json.dumps(extra['spec'], indent=2) + '\n')
metadata = dict(meta, ref=meta['account'] + '/sc203-v23-report-pcm16',
                title='SC203 PCM16 original report metadata', script=str(folder / 'run.py'))
metadata['script_sha256'] = sha(folder / 'run.py')
(folder / 'spec.json').write_text(json.dumps(metadata, indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_PCM16_METADATA_RECOVERY', documents=docs,
              certificate=cert, original_failure=failure, original_submission=pin(parent / 'submission.json'),
              original_payload_sha256=meta['payload_sha256'], folder=str(folder),
              recovery_number=2, failure_type='pre-statistic metadata identity mismatch',
              metric_calls=0, statistical_calls=0, local_tests=0, gpu_hours=0, scientific_changes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
shutil.copyfile('.qa/v21/scripts/pareto_report_manifest_worker_v23.py', dest / 'pareto_report_manifest_worker_v23.py')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — report PCM16 identity mismatch\n\n'
        '- Item: metadata r1 rejected original-f0-metadata before statistics; no score changed.\n'
        '- Evidence: `' + str(dest / 'receipt.json') + '` pins original failure and corrected 20-test certificate.\n'
        '- Attempts: launcher import recovery followed by a distinct metadata identity failure; second pre-statistic recovery prepared.\n'
        '- Remedy: use pinned render PCM16 hashes with exact score/render provenance and support checks. Preserve r1, all scores and frozen requests.\n'
        '- User decision: none within W.6/5e; F1/F2 still require their independent gates.\n')
progress('RESULT v23/PCM16 metadata recovery prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind certified PCM16 metadata recovery',
    'Verify private inputs and first-submit the corrected metadata transport; bind original F0 seal exporters after certificate verification. Preserve both running F0 gates and all sealed metrics.',
    [folder, dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)
