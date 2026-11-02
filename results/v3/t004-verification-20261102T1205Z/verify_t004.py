"""T004 acceptance evidence, preserving every pre-task result and report."""
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, 'src')
from msr_lab.paper import NUMBER, documents, digest
from msr_lab.provenance import run_directory, write_json

root = Path.cwd()
base = Path('.codex-orchestrator/verification/T004')
out = Path('results/v3/t004-verification-20261102T1205Z')
fast = Path(str(out) + '-fast')
ready = Path(str(out) + '-readiness')
checkout = root / '.qa/t004-checkout'
originals = json.loads((base / 'preserved-before.json').read_text())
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
                                    (str(Path.home()), '$HOME'),
                                    (str(Path(sys.base_prefix).resolve()), '$PYTHON_RUNTIME'),
                                    (sys.base_prefix, '$PYTHON_RUNTIME')]:
            value = value.replace(prefix, replacement)
        data = value.encode('utf-8')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('xb') as stream:
        stream.write(data)
    portable = destination.relative_to(root) if destination.is_absolute() else destination
    exports.append({'path': str(portable), 'raw_sha256': hashlib.sha256(raw).hexdigest(),
                    'export_sha256': hashlib.sha256(data).hexdigest(), 'changed': raw != data})


with run_directory(out, 'python ' + str(base / 'verify_t004.py'),
                   kind='retrospective_paper_acceptance_audit',
                   packages=['pytest', 'pytest-cov', 'ruff', 'torch', 'python-docx']) as record:
    record['evaluated_commit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip()
    record['isolated_checkout'] = '.qa/t004-checkout'
    record['confirmation_open'] = False
    record['test_audio_consumed'] = False
    record['commands'] = []
    shutil.copyfile(__file__, out / 'verify_t004.py')
    commands = [
        ('make-test', ['make', 'test'], 0),
        ('paper-audit', ['python', 'scripts/v3/check_paper.py'], 0),
        ('path-audit', ['python', 'scripts/final_check.py', '--scan-paths'], 0),
        ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)], 0),
        ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)], 2),
        ('exclusive-output', ['python', 'scripts/v3/build_paper.py',
                              '--out', 'results/v3/t004-paper-20261102T1156Z'], 1),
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
    for name in ['generate-paper.log', 'generate-paper-final.log', 'render-word.log',
                 'render-word-final.log', 'precommit-test-initial.log', 'layout-fix-test.log']:
        export(base / name, out / name)
    for image in sorted((root / '.qa/t004-word-render-final').glob('page-*.png')):
        export(image, out / 'word-qa' / image.name)
    qa = dict(inspected_utc=datetime.now(timezone.utc).isoformat(),
              report='results/v3/t004-paper-20261102T1156Z/Bao_cao_MSR.docx',
              report_sha256=digest('results/v3/t004-paper-20261102T1156Z/Bao_cao_MSR.docx'),
              renderer='documents skill render_docx.py; bundled runtime 26.1026.10807',
              render_command='python <documents-skill>/render_docx.py results/v3/t004-paper-20261102T1156Z/Bao_cao_MSR.docx --output_dir .qa/t004-word-render-final --emit_pdf',
              render_exit_code=0, render_elapsed_seconds=None,
              timing_note='Render process duration was not separately recorded; do not infer it from a folder name.',
              pages=[dict(page=i, image=f'word-qa/page-{i}.png', sha256=digest(out / f'word-qa/page-{i}.png'),
                          inspected=True, issues=[]) for i in [1, 2]],
              verdict='Word visual QA PASS: black undecorated title, intact tables, readable Vietnamese, no clipped text',
              first_render='Preserved t004-paper-20261102T1153Z; title border and narrow header corrected in a fresh run',
              publication_J_pass=False)
    write_json(out / 'word_visual_qa.json', qa)
    outputs, provenance = documents(checkout)
    traces = []
    for name, content in outputs.items():
        for match in NUMBER.finditer(content):
            owners = [o for o in provenance['occurrences'][name]
                      if o['start'] <= match.start() and match.end() <= o['end']]
            assert len(owners) == 1, (name, match.group())
            fact = provenance['facts'][owners[0]['key']]
            with (checkout / fact['source_csv']).open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            assert rows[fact['row_number'] - 2][fact['column']] == fact['value']
            error = abs(Decimal(fact['value']) - Decimal(fact['display'])) if fact['numeric'] else None
            assert error is None or error <= Decimal('0.000001')
            traces.append(dict(artifact=name, token=match.group(), start=match.start(), end=match.end(),
                               fact=fact['key'], csv=fact['source_csv'], row=fact['row_number'],
                               column=fact['column'], absolute_error=str(error), status=fact['status']))
    with (out / 'all_numeric_tokens.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(traces[0]))
        writer.writeheader()
        writer.writerows(traces)
    changed = [name for name, checksum in originals.items() if digest(root / name) != checksum]
    write_json(out / 'preserved_files_before.json', originals)
    write_json(out / 'preserved_files_after.json', {name: digest(root / name) for name in originals})
    with (base / 'preserved-files.diff').open('w') as log:
        diff = subprocess.run(['diff', '-u', str(out / 'preserved_files_before.json'),
                               str(out / 'preserved_files_after.json')], stdout=log, stderr=subprocess.STDOUT)
    export(base / 'preserved-files.diff', out / 'preserved-files.diff')
    path_audit = json.loads((out / 'path-audit.log').read_text())
    coverage = json.loads((out / 'make_test_coverage.json').read_text())['totals']['percent_covered']
    paper_audit = json.loads((fast / 'paper_audit.json').read_text())
    rubric = list(csv.DictReader((fast / 'rubric_status.csv').open()))
    acceptance = dict(evaluated_commit=record['evaluated_commit'], G=paper_audit['G'],
                      all_numeric_tokens_traced=True, numeric_tokens_by_artifact={
                          name: sum(t['artifact'] == name for t in traces) for name in outputs},
                      facts=paper_audit['facts_checked'], max_absolute_error=paper_audit['max_absolute_error'],
                      unsupported_claims=paper_audit['unsupported_claims'],
                      scanner_pass=path_audit['pass'], coverage_percent=coverage,
                      preserved_file_count=len(originals), changed_preserved_files=changed,
                      manifest_diff_exit=diff.returncode,
                      rubric={row['id']: row['status'] for row in rubric},
                      research_status='CHƯA DONE', confirmation_open=False)
    acceptance['task_acceptance_pass'] = (
        paper_audit['numbers_pass'] and not paper_audit['unsupported_claims'] and path_audit['pass']
        and not changed and diff.returncode == 0 and coverage >= 90
        and acceptance['rubric']['G'] == 'PASS')
    write_json(out / 'acceptance_check.json', acceptance)
    write_json(out / 'log_export.json', {'policy': 'New text exports replace local prefixes only; original files are unchanged.',
                                        'files': exports})
    assert acceptance['task_acceptance_pass']
    print(json.dumps(acceptance, ensure_ascii=False, indent=2), flush=True)
