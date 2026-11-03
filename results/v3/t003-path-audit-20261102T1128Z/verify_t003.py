"""T003 read-only acceptance evidence; CPU fixtures and existing CSVs only."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, 'src')
from msr_lab.provenance import run_directory, write_json

root = Path.cwd()
base = Path('.codex-orchestrator/verification/T003-20261102T1115Z/retry')
out = Path('results/v3/t003-path-audit-20261102T1128Z')
fast = Path(str(out) + '-fast')
ready = Path(str(out) + '-readiness')
checkout = root / '.qa/t003-retry-checkout'
originals = json.loads((base / 'preserved_before.json').read_text())
env = dict(os.environ, PATH=str(root / '.venv/bin') + os.pathsep + os.environ['PATH'],
           PYTHON='python', PYTHONPATH='src')
exports = []


def export(source, destination):
    raw = source.read_bytes()
    data = raw
    try:
        value = raw.decode('utf-8')
    except UnicodeDecodeError:
        pass
    else:
        for prefix, replacement in [(str(checkout), '$CHECKOUT'), (str(root), '$REPO'),
                                    (str(Path.home()), '$HOME')]:
            value = value.replace(prefix, replacement)
        data = value.encode('utf-8')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(data)
    exports.append({'path': str(destination.relative_to(root) if destination.is_absolute() else destination), 'raw_sha256': hashlib.sha256(raw).hexdigest(),
                    'export_sha256': hashlib.sha256(data).hexdigest(), 'changed': raw != data})


def manifest(path, rows):
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, ['path', 'sha256'])
        writer.writeheader()
        writer.writerows(rows)


with run_directory(out, 'python ' + str(base / 'verify_t003.py'),
                   kind='read_only_path_and_preservation_audit',
                   packages=['pytest', 'pytest-cov', 'ruff', 'torch']) as record:
    record['evaluated_commit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip()
    record['isolated_checkout'] = '.qa/t003-retry-checkout'
    record['confirmation_open'] = False
    record['test_audio_consumed'] = False
    record['commands'] = []
    shutil.copyfile(__file__, out / 'verify_t003.py')
    manifest(out / 'preserved_files.csv', originals)
    commands = [
        ('make-test', ['make', 'test'], 0),
        ('verify-pilot', ['python', 'tools/verify_pilot.py'], 0),
        ('path-audit', ['python', 'scripts/final_check.py', '--scan-paths'], 0),
        ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)], 0),
        ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)], 2),
    ]
    for label, command, expected in commands:
        start = time.perf_counter()
        with (base / (label + '.log')).open('w') as log:
            result = subprocess.run(command, cwd=checkout, env=env, stdout=log, stderr=subprocess.STDOUT)
        elapsed = time.perf_counter() - start
        record['commands'].append({'command': command, 'exit_code': result.returncode,
                                   'expected_exit_code': expected, 'elapsed_seconds': elapsed})
        export(base / (label + '.log'), out / (label + '.log'))
        print(label, 'exit', result.returncode, 'elapsed_seconds', elapsed, flush=True)
        assert result.returncode == expected, label
        if label == 'make-test':
            export(checkout / '.qa/coverage.json', out / 'make_test_coverage.json')
    for folder in [fast, ready]:
        (root / folder).mkdir(parents=True, exist_ok=False)
        for source in sorted((checkout / folder).rglob('*')):
            if source.is_file():
                export(source, root / folder / source.relative_to(checkout / folder))
    current = [{'path': item['path'], 'sha256': hashlib.sha256((root / item['path']).read_bytes()).hexdigest()}
               for item in originals]
    manifest(out / 'preserved_files_after.csv', current)
    changed = [a['path'] for a, b in zip(originals, current) if a != b]
    with (base / 'preserved-files.diff').open('w') as log:
        result = subprocess.run(['diff', '-u', str(out / 'preserved_files.csv'),
                                 str(out / 'preserved_files_after.csv')], stdout=log, stderr=subprocess.STDOUT)
    export(base / 'preserved-files.diff', out / 'preserved-files.diff')
    path_audit = json.loads((out / 'path-audit.log').read_text())
    write_json(out / 'path_audit.json', path_audit)
    coverage = json.loads((out / 'make_test_coverage.json').read_text())['totals']['percent_covered']
    acceptance = {'evaluated_commit': record['evaluated_commit'],
                  'scanner_pass': path_audit['pass'], 'remaining_hit_files': len(path_audit['matches']),
                  'undisclosed': path_audit['undisclosed'], 'stale_disclosures': path_audit['stale_disclosures'],
                  'pilot_verification_exit': record['commands'][1]['exit_code'],
                  'preserved_file_count': len(originals), 'changed_preserved_files': changed,
                  'manifest_diff_exit': result.returncode, 'coverage_percent': coverage,
                  'task_acceptance_pass': path_audit['pass'] and not changed and result.returncode == 0,
                  'research_status': 'CHƯA DONE', 'confirmation_open': False}
    write_json(out / 'acceptance_check.json', acceptance)
    write_json(out / 'log_export.json', {'policy': 'Only new text exports replace checkout/repo/home prefixes; legacy evidence is never rewritten.',
                                        'files': exports})
    assert acceptance['task_acceptance_pass']
    print(json.dumps(acceptance, ensure_ascii=False, indent=2), flush=True)
