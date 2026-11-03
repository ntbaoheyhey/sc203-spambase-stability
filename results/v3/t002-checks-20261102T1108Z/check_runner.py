"""Run required CPU checks in an isolated checkout; export path-safe evidence."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time

from msr_lab.provenance import run_directory, write_json

root = Path.cwd()
checkout = root / '.qa/t002-checkout'
logs = root / '.codex-orchestrator/verification/T002-20261102T1103Z'
out = Path('results/v3/t002-checks-20261102T1108Z')
fast = Path('results/v3/t002-checks-20261102T1108Z-fast')
ready = Path('results/v3/t002-readiness-20261102T1108Z')
env = dict(os.environ, PATH=str(root / '.venv/bin') + os.pathsep + os.environ['PATH'], PYTHONPATH='src')
for name in ['SONG_IDS.md', 'BLOCKERS.md']:
    shutil.copyfile(root / 'docs' / name, checkout / 'docs' / name)
exports = []


def export(source, destination):
    payload = source.read_bytes()
    original = payload
    for prefix, replacement in [(str(checkout), '$CHECKOUT'), (str(root), '$REPO'), (str(Path.home()), '$USER_HOME')]:
        payload = payload.replace(prefix.encode(), replacement.encode())
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    exports.append({'path': str(destination), 'raw_sha256': hashlib.sha256(original).hexdigest(),
                    'exported_sha256': hashlib.sha256(payload).hexdigest(), 'changed': payload != original})


with run_directory(out, 'PYTHONPATH=src python .codex-orchestrator/verification/T002-20261102T1103Z/check_runner.py',
                   kind='isolated_CPU_software_and_readiness_checks', packages=['pytest', 'pytest-cov', 'ruff', 'torch']) as record:
    shutil.copyfile(__file__, out / 'check_runner.py')
    commands = [('make-test', ['make', 'test']),
                ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)]),
                ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)])]
    executed = []
    for name, command in commands:
        started = datetime.now(timezone.utc).isoformat()
        start = time.perf_counter()
        with (logs / (name + '.log')).open('w') as stream:
            code = subprocess.run(command, cwd=checkout, env=dict(env, PYTHON='python'), stdout=stream, stderr=subprocess.STDOUT).returncode
        elapsed = time.perf_counter() - start
        executed.append({'command': command, 'environment': {'PYTHON': 'python', 'PYTHONPATH': 'src'},
                         'exit_code': code, 'started_utc': started, 'elapsed_seconds': elapsed})
        export(logs / (name + '.log'), out / (name + '.log'))
        if name == 'make-test':
            export(checkout / '.qa/coverage.json', out / 'make_test_coverage.json')
        print(name, 'exit=', code, 'seconds=', elapsed, flush=True)
    for folder in [fast, ready]:
        assert not folder.exists()
        folder.mkdir()
        for source in (checkout / folder).rglob('*'):
            if source.is_file():
                export(source, folder / source.relative_to(checkout / folder))
    write_json(out / 'log_export.json', {'policy': 'Only local path prefixes replaced; numbers unchanged. Raw files retained in isolated checkout/verification.', 'files': exports})
    record.update(commands=executed, checkout='.qa/t002-checkout',
                  checkout_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip(),
                  checkout_docs='Uncommitted T002 SONG_IDS.md and BLOCKERS.md copied for checking; code at recorded commit.',
                  confirmation_open=False, inference=False, training=False)
    assert [item['exit_code'] for item in executed] == [0, 0, 2]
    print('Expected exit codes confirmed; no ALL PASS or confirmatory claim.', flush=True)
