"""Advance existing v31 dependencies using metadata and committed Kaggle packages.

Run one pass in the active chat. The existing sole dispatcher owns all submission,
status refresh and collection. This script invokes only existing verification,
preparation and report commands and skips every already-created artifact.
"""
import ast
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

PYTHON = '.qa/v15-remote/bin/python'
JOBS = Path('outputs/v25/jobs')
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from account_pool import c1_guard


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def proof(job):
    version = 'v29' if job.startswith('v29-') else 'v30'
    return Path('outputs') / version / 'provenance' / (job + '_verified.json')


def guard():
    c1_guard()
    assert not Path('STOP').is_file() and not Path('../../STOP').is_file()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    for pin in read('.qa/legacy_uncommitted_20261115T161236Z/SHA256.json'):
        assert sha(pin['path']) == pin['sha256'], pin['path']
    pid = int(Path('.qa/v28/cpu_dispatch.pid').read_text().strip())
    os.kill(pid, 0)
    command = subprocess.check_output(['ps', '-p', str(pid), '-o', 'command='], text=True)
    assert 'dispatch_mentor_cpu.py --watch' in command
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip(), 'Foreign staged changes'


def execute(script, *args):
    guard()
    subprocess.run([PYTHON, script, *args], check=True)


def commit(paths, message):
    guard()
    paths = list(dict.fromkeys(str(path) for path in paths))
    assert paths and all(Path(path).is_file() for path in paths)
    forbidden = {pin['path'] for pin in read('.qa/legacy_uncommitted_20261115T161236Z/SHA256.json')}
    assert not forbidden.intersection(paths)
    subprocess.run(['git', 'add', '--', *paths], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    subprocess.run(['git', '-c', 'core.hooksPath=.githooks', 'commit', '-m', message], check=True)
    subprocess.run(['git', 'push', 'origin', 'HEAD:research-v5-panel'], check=True)
    from lane_c1 import update_status
    update_status()


def verifier(job):
    if job.startswith('v29-'):
        return ['scripts/v29/verify_localisation_job.py', job]
    if job == 'v30-h3-summary-r1':
        return ['scripts/v30/verify_h3_summary.py']
    names = {'h1': 'verify_h1_job.py', 'h2': 'verify_h2_length.py',
             'h3': 'verify_h3.py', 'h4': 'verify_h4.py', 'h7': 'verify_h7.py'}
    return ['scripts/v30/' + names[job.split('-')[1]], job]


def package_paths(job):
    folder = JOBS / job
    manifest = read(folder / 'manifest.json')
    metadata = read(folder / 'kernel-metadata.json')
    assert manifest['status'] == 'PREPARED'
    assert metadata['is_private'] and not metadata['enable_gpu']
    assert metadata['id'] == manifest['kernel_ref']
    assert sha(folder / 'run.py') == manifest['script_sha256']
    bundle = unpack(folder / 'run.py')
    for pin in manifest['inputs']:
        assert sha(pin['ref']) == pin['sha256'], pin['ref']
    for name, source in bundle['files'].items():
        if name.endswith('.py'):
            ast.parse(source, filename=name)
        assert hashlib.sha256(source.encode()).hexdigest() == bundle['spec']['source_hashes'][name]
    return [folder / name for name in ['run.py', 'kernel-metadata.json', 'manifest.json']]


def main():
    guard()
    core = read('outputs/v29/provenance/core_scoring_attempts.json')['jobs']
    # Read the exact submitted supplement names instead of inferring their width.
    supplement = sorted(p.parent.name for p in JOBS.glob('v29-test-supplement-*/manifest.json'))
    assert len(supplement) == 60
    bundle_map = read('outputs/v29/provenance/bundle_attempts.json')['bundles']
    bundles = [row['job'] for records in bundle_map.values() for row in records]
    h2 = [f'v30-h2-length-score-l{label}-p{part}-r1'
        for label in ['10', '20', '20p1', '25', '29p9', '30'] for part in range(4)]
    models = ['audiosr', 'resemble', 'apollo']
    h3 = [f'v30-h3-{model}-{phase}-r1' for model in models
        for phase in ['infer', *[f'score-p{i}' for i in range(4)], 'aggregate']]
    h4 = ['v30-h4-infer-r2', *[f'v30-h4-score-p{i}-r1' for i in range(4)], 'v30-h4-aggregate-r1']
    h7 = [f'v30-h7-score-p{i}-r1' for i in range(4)]
    jobs = [*core, *supplement, *bundles, 'v29-test-aggregate-r1',
        'v30-h1-aggregate-r1', *h2, 'v30-h2-length-aggregate-r1',
        *h7, 'v30-h7-aggregate-r1', *h3, *h4, 'v30-h3-summary-r1']
    paths = []; verified = []; alerts = []
    for job in jobs:
        folder = JOBS / job
        if proof(job).exists() or not (folder / 'manifest.json').exists():
            continue
        manifest = read(folder / 'manifest.json')
        if manifest['status'] in ['ERROR', 'CANCEL_ACKNOWLEDGED', 'BLOCKED_FEASIBILITY']:
            alerts.append(dict(job=job, status=manifest['status']))
            continue
        if manifest['status'] != 'COMPLETE' or not manifest.get('end_utc') or not manifest.get('outputs'):
            continue
        execute(*verifier(job))
        paths += [folder / 'manifest.json', proof(job), *[pin['path'] for pin in manifest['outputs']]]
        if (folder / 'kernel.log').exists():
            paths.append(folder / 'kernel.log')
        verified.append(job)
    if verified:
        commit(paths, f'Verify {len(verified)} completed v31 Kaggle jobs')
    tasks = []
    for block, item in enumerate(bundle_map['core']):
        tasks.append((item['job'], core[15*block:15*(block+1)],
            ['scripts/v29/prepare_localisation_aggregate.py', 'bundle', '--kind', 'core', '--block', str(block)]))
    tasks.append(('v29-test-aggregate-r1', [*core, *supplement, *bundles],
        ['scripts/v29/prepare_localisation_aggregate.py', 'aggregate']))
    tasks.append(('v30-h2-length-aggregate-r1', h2,
        ['scripts/v30/prepare_h2_length_aggregate.py']))
    tasks.append(('v30-h7-aggregate-r1', ['v30-h1-aggregate-r1', *h7],
        ['scripts/v30/prepare_h7_aggregate.py']))
    for model in models:
        inference = f'v30-h3-{model}-infer-r1'
        scores = [f'v30-h3-{model}-score-p{i}-r1' for i in range(4)]
        for part, job in enumerate(scores):
            tasks.append((job, [inference], ['scripts/v30/prepare_h3_score.py', model, '--part', str(part)]))
        tasks.append((f'v30-h3-{model}-aggregate-r1', [inference, *scores],
            ['scripts/v30/prepare_h3_aggregate.py', model]))
    tasks.append(('v30-h4-aggregate-r1', h4[:-1], ['scripts/v30/prepare_h4_aggregate.py']))
    tasks.append(('v30-h3-summary-r1', [f'v30-h3-{model}-aggregate-r1' for model in models],
        ['scripts/v30/prepare_h3_summary.py']))
    prepared = []
    for job, dependencies, command in tasks:
        if (JOBS / job).exists() or not all(proof(dependency).exists() for dependency in dependencies):
            continue
        execute(*command)
        commit(package_paths(job), 'Prepare verified v31 dependency ' + job)
        prepared.append(job)
    # Existing renderers copy only full verified Kaggle results. Their receipts
    # prevent repeated rendering, just as proofs prevent repeated verification.
    reports = [
        (f'v30-{track}-' + ('length-' if track == 'h2' else '') + 'aggregate-r1',
         f'outputs/v30/provenance/{track}_report_rendered.json',
         ['scripts/v30/render_verified_aggregate.py', track],
         [f'docs/v30/results/{track.upper()}_AGGREGATE.md'])
        for track in ['h2', 'h4']
    ]
    reports.append(('v29-test-aggregate-r1',
        'outputs/v29/provenance/localisation_report_rendered.json',
        ['scripts/v29/report_localisation.py'],
        ['docs/v29/LOCALISATION_REPORT.md', 'docs/v26/CHAT_OUTBOX.md']))
    rendered = []
    for job, receipt, command, documents in reports:
        if not proof(job).exists() or Path(receipt).exists():
            continue
        execute(*command)
        commit([receipt, *documents], 'Report verified v31 aggregate ' + job)
        rendered.append(job)
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(),
        verified=verified, prepared=prepared, rendered=rendered, alerts=alerts,
        submission_calls=0, collection_calls=0, numerical_calls_local=0)), flush=True)


if __name__ == '__main__':
    main()
