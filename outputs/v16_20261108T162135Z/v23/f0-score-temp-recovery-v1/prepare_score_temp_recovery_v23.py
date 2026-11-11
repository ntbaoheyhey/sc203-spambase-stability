"""Preserve failed scoring and repair only its Kaggle temporary-directory setup."""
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


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def unpack(folder):
    meta = read(pin(folder / 'spec.json')['path'])
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    source = Path(meta['script']).read_text()
    tree = ast.parse(source)
    encoded, = [node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(pin(folder / 'inputs.json')['path'])
    return meta, payload, source.split('sys.path.insert(0,str(Path.cwd()))\n', 1)[1].rstrip('\n')


documents = reenter()
dest = BASE.parent / 'v23/f0-score-temp-recovery-v1'
assert not dest.exists()
original = BASE / 'dft-f0-score-01-v23'
failure_pin = pin(original / 'collected-summary/final-score-launch/failure.json')
failure = read(failure_pin['path'])
assert read(pin(original / 'latest-status.json')['path'])['status'] == 'ERROR'
assert failure['stage'] == 'certified-original-scorer'
assert failure['error_type'] == 'FileNotFoundError'
assert failure['guard'] == "[Errno 2] No such file or directory: '/kaggle/temp/v20-visqol'"
partial_pin = pin(original / 'collected-summary/dft-f0-scored/failure.json')
assert read(partial_pin['path'])['completed_samples'] == 0
meta, payload, entry = unpack(original)
execution = payload['files']['sonic_panel/dft_f0_execution.py']
score = execution.split('def score_main(', 1)[1]
assert score.index('extra = Extras(engine, spec)') < score.index('for sample, record in sorted(rendered.items()):')
assert 'learned=False' in score[:score.index('extra = Extras(engine, spec)')]
assert 'target.mkdir(exist_ok=True)' in payload['files']['ablation_metrics.py']

progress('PRE-STEP v23/F0 scorer temporary-directory recovery: authority=5c pre-metric infrastructure recovery/W.6/5b; duplicate check=original ERROR, collected failure and certified source order before the first score_sample; accounts=lquangnhtt/vientaifjs, preparation only/GPU=0. Preserve failed owner, all scientific bytes and unused FGD bundles; create only the missing Kaggle temporary parent before the unchanged scorer.')
dest.mkdir(parents=True)
jobs = []
paths = [dest]
for old_name, new_name, recovery in [
    ('dft-f0-score-01-v23', 'dft-f0-score-01-r1-v23', True),
    ('fgd-f0-score-01-dist-v23', 'fgd-f0-score-01-temp-v23', False),
]:
    old = BASE / old_name
    new = BASE / new_name
    old_meta, old_payload, old_entry = unpack(old)
    assert not new.exists()
    assert not any(item['ref'] == old_meta['account'] + '/sc203-v20-' + new_name + '-20261110'
                   for item in read(BASE / 'kaggle-runs.json')['runs'])
    if not recovery:
        assert not (old / 'submission-intent.json').exists() and not (old / 'submission.json').exists()
    files = {}
    for relative, body in old_payload['files'].items():
        path = dest / 'package' / old_name / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[relative] = str(path)
    marker = 'from f0_final_score_worker_v23 import main\n'
    assert old_entry.count(marker) == 1
    remedy = "Path('/kaggle/temp').mkdir(parents=True, exist_ok=True)\n"
    new_entry = old_entry.replace(marker, remedy + marker)
    folder = pack(new_name, old_meta['account'], files, new_entry, old_payload['spec'],
                  timeout=old_meta['timeout_s'], datasets=old_meta['datasets'], kernels=old_meta['kernels'])
    new_meta = read(folder / 'spec.json')
    assert new_meta['payload_sha256'] == old_meta['payload_sha256']
    assert read(folder / 'inputs.json') == old_payload['spec']
    jobs.append(dict(folder=str(folder), account=old_meta['account'],
                     original_spec=pin(old / 'spec.json'), recovery_attempt=1 if recovery else 0,
                     original_payload_sha256=old_meta['payload_sha256'],
                     new_payload_sha256=new_meta['payload_sha256'],
                     scientific_source_and_spec_bytes_identical=True,
                     supersedes_unsubmitted=not recovery, source_refs=old_meta['kernels']))
    paths.append(folder)

plan = dest / 'score-access-plan.json'
plan.write_text(json.dumps(dict(jobs=[row for row in jobs if row['account'] == 'vientaifjs']), indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_PREMETRIC_DIRECTORY_RECOVERY', documents=documents,
              failure=failure_pin, partial_failure=partial_pin,
              diagnosis='Missing /kaggle/temp parent in new learned=False scoring sessions; original learned baseline setup created it incidentally.',
              new_metric_calls_before_failure=0,
              evidence_limit='Zero completed samples plus exact traceback and certified source order before any score_sample. Original partial outputs preserved; no full inventory claim.',
              remedy='Create /kaggle/temp recursively in the launch entry only; numerical payload and spec remain byte-identical.',
              jobs=jobs, access_plan=str(plan), local_tests_executed=0,
              submissions=0, metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## ' + utc() + ' — first DFT scorer temporary-directory failure\n\n'
        '- Item: missing /kaggle/temp parent prevents ViSQOL setup; zero samples scored and failure occurs before the first metric call.\n'
        '- Evidence: `' + str(dest / 'receipt.json') + '`; original traceback, partial report and scientific code retained.\n'
        '- Attempts: one original pre-metric failure; first diagnosed recovery prepared, not submitted.\n'
        '- Next: create only the missing temporary parent in the launch entry; verify inputs and capacity, then submit the distinct recovery once. Apply the same setup to the never-submitted FGD scorer.\n'
        '- User decision: none under existing pre-metric recovery authority; metric pins and gates remain unchanged.\n')
paths.remove(dest)
paths += [dest / 'receipt.json', dest / Path(__file__).name, plan, blocked]
progress('RESULT v23/F0 temporary-directory remedy prepared with byte-identical scientific payloads; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 diagnose ViSQOL temp setup and preserve scorer recovery',
           'Verify private inputs and free slots for dft-f0-score-01-r1-v23 and fgd-f0-score-01-temp-v23; submit each once. Complete remaining render partitions and original Pareto collection. F1/F2 remain gated.', paths)
print(json.dumps(dict(status=record['status'], jobs=[row['folder'] for row in jobs], access_plan=str(plan))), flush=True)
