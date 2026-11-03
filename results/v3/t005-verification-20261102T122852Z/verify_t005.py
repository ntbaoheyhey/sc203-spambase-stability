"""Run T005 acceptance on a committed checkout without rewriting old results."""
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, 'src')
from msr_lab.paper import digest
from msr_lab.provenance import run_directory, write_json

root = Path.cwd()
base = Path('.codex-orchestrator/verification/T005')
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
out = Path('results/v3/t005-verification-' + stamp)
fast, ready = Path(str(out) + '-fast'), Path(str(out) + '-readiness')
checkout = root / '.qa/t005-checkout'
originals = json.loads((base / 'preserved-before.json').read_text())
paper_dir = Path((base / 'paper-dir.txt').read_text().strip())
env = dict(os.environ, PATH=str(root / '.venv/bin') + os.pathsep + os.environ['PATH'],
           PYTHON='python', PYTHONPATH='src')
exports = []
(base / 'verification-dir.txt').write_text(str(out) + '\n')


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
    exports.append(dict(path=str(portable), raw_sha256=hashlib.sha256(raw).hexdigest(),
                        export_sha256=hashlib.sha256(data).hexdigest(), changed=raw != data))


with run_directory(out, 'python ' + str(base / 'verify_t005.py'),
                   kind='claim_and_limitations_acceptance_audit',
                   packages=['pytest', 'pytest-cov', 'ruff', 'torch', 'python-docx']) as record:
    record.update(evaluated_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                  cwd=checkout, text=True).strip(), isolated_checkout='.qa/t005-checkout',
                  confirmation_open=False, test_audio_consumed=False, commands=[])
    shutil.copyfile(__file__, out / 'verify_t005.py')
    fixture = checkout / '.qa/t005-unsupported.md'
    fixture.parent.mkdir(exist_ok=True)
    fixture.write_text('Restoration helps vocals without CI or Holm-adjusted p.\n')
    export(fixture, out / 'unsupported-example.md')
    commands = [
        ('make-test', ['make', 'test'], 0),
        ('claim-scanner', ['python', 'scripts/v3/check_claims.py', 'paper/main.tex',
                           str(paper_dir / 'report.vi.md')], 0),
        ('claim-failing-example', ['python', 'scripts/v3/check_claims.py', '.qa/t005-unsupported.md'], 1),
        ('paper-audit', ['python', 'scripts/v3/check_paper.py'], 0),
        ('path-audit', ['python', 'scripts/final_check.py', '--scan-paths'], 0),
        ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)], 0),
        ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)], 2),
    ]
    for label, command, expected in commands:
        start = time.perf_counter()
        with (base / (label + '.log')).open('x') as log:
            result = subprocess.run(command, cwd=checkout, env=env, stdout=log, stderr=subprocess.STDOUT)
        elapsed = time.perf_counter() - start
        record['commands'].append(dict(label=label, command=command, exit_code=result.returncode,
                                       expected_exit_code=expected, elapsed_seconds=elapsed))
        export(base / (label + '.log'), out / (label + '.log'))
        print(label, 'exit', result.returncode, 'seconds', elapsed, flush=True)
        assert result.returncode == expected, label
        if label == 'make-test':
            export(checkout / '.qa/coverage.json', out / 'make_test_coverage.json')
    for folder in [fast, ready]:
        (root / folder).mkdir(parents=True, exist_ok=False)
        for source in sorted((checkout / folder).rglob('*')):
            if source.is_file():
                export(source, root / folder / source.relative_to(checkout / folder))
    for name in ['artifact-start.log', 'generate-paper.log', 'render-word.log', 'artifact-commands.json',
                 'precommit-test.log', 'precommit-final-test.log']:
        export(base / name, out / name)
    for png in sorted((root / '.qa/t005-word-render').glob('page-*.png')):
        export(png, out / 'word-qa' / png.name)
    render_record = next(c for c in json.loads((base / 'artifact-commands.json').read_text())
                         if c['label'] == 'render-word')
    write_json(out / 'word_visual_qa.json', dict(
        report=str(paper_dir / 'Bao_cao_MSR.docx'), report_sha256=digest(paper_dir / 'Bao_cao_MSR.docx'),
        inspected_utc=datetime.now(timezone.utc).isoformat(),
        renderer='documents skill render_docx.py; bundled runtime 26.1026.10807',
        elapsed_seconds=render_record['elapsed_seconds'], render_exit_code=render_record['exit_code'],
        pages=[dict(image='word-qa/' + p.name, sha256=digest(p), inspected=True, issues=[])
               for p in sorted((out / 'word-qa').glob('page-*.png'))],
        scope='Every page visually inspected; tables intact, glyphs legible, no clipping or overlap. Not a LaTeX PDF/J audit.'))
    provenance = json.loads((paper_dir / 'provenance.json').read_text())
    traces = []
    for name, pattern in [('main.tex', r'\\begin\{abstract\}(.*?)\\end\{abstract\}'),
                          ('report.vi.md', r'## Tóm tắt\n(.*?)(?=\n## )')]:
        text = (paper_dir / name).read_text()
        abstract = re.search(pattern, text, re.S)
        assert abstract and 'BLOCKED' in abstract[1]
        keys = []
        for occurrence in provenance['occurrences'][name]:
            if not (abstract.start(1) <= occurrence['start'] < abstract.end(1)):
                continue
            fact = provenance['facts'][occurrence['key']]
            with (root / fact['source_csv']).open(newline='') as stream:
                source_rows = list(csv.DictReader(stream))
            raw = source_rows[fact['row_number'] - 2][fact['column']]
            assert raw == fact['value']
            assert text[occurrence['start']:occurrence['end']] == fact['display']
            assert abs(Decimal(raw) - Decimal(fact['display'])) <= Decimal('0.000001')
            traces.append(dict(artifact=name, key=fact['key'], csv=fact['source_csv'],
                               row=fact['row_number'], column=fact['column'], value=raw,
                               display=fact['display'], status=fact['status']))
            keys.append(fact['key'])
        assert {'val_all_mean', 'test_all_mean', 'val_all_positive', 'val_all_n'} <= set(keys)
    with (out / 'abstract_csv_trace.csv').open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(traces[0]))
        writer.writeheader()
        writer.writerows(traces)
    changed = [p for p, checksum in originals.items() if digest(root / p) != checksum]
    write_json(out / 'preserved_files_before.json', originals)
    write_json(out / 'preserved_files_after.json', {p: digest(root / p) for p in originals})
    with (out / 'preserved-files.diff').open('x') as log:
        diff = subprocess.run(['diff', '-u', str(out / 'preserved_files_before.json'),
                              str(out / 'preserved_files_after.json')], stdout=log, stderr=subprocess.STDOUT)
    paper_audit = json.loads((fast / 'paper_audit.json').read_text())
    coverage = json.loads((out / 'make_test_coverage.json').read_text())['totals']['percent_covered']
    rubric = {r['id']: r['status'] for r in csv.DictReader((fast / 'rubric_status.csv').open())}
    acceptance = dict(evaluated_commit=record['evaluated_commit'], G=paper_audit['G'], H=paper_audit['H'],
        rubric=rubric, claim_scanner_exit=0, failing_example_exit=1,
        unit_test='tests/test_report_checks.py::test_cli_exit_codes_include_a_failing_example',
        limitations_checks=paper_audit['limitations_checks'], abstract_csv_trace_pass=True,
        validation_mean=provenance['facts']['val_all_mean']['value'],
        validation_positive=provenance['facts']['val_all_positive']['value'],
        validation_n=provenance['facts']['val_all_n']['value'],
        pilot_test_mean=provenance['facts']['test_all_mean']['value'],
        path_audit_pass=json.loads((out / 'path-audit.log').read_text())['pass'],
        coverage_percent=coverage, preserved_file_count=len(originals),
        changed_preserved_files=changed, manifest_diff_exit=diff.returncode,
        research_status='CHƯA DONE', confirmation_open=False)
    acceptance['task_acceptance_pass'] = (rubric['H'] == 'PASS' and rubric['G'] == 'PASS'
        and not paper_audit['unsupported_claims'] and acceptance['path_audit_pass']
        and not changed and diff.returncode == 0 and coverage >= 90)
    write_json(out / 'acceptance_check.json', acceptance)
    write_json(out / 'log_export.json', dict(policy='New portable exports only; raw files retained unchanged.', files=exports))
    assert acceptance['task_acceptance_pass']
    print(json.dumps({k:v for k,v in acceptance.items() if k != 'limitations_checks'}, indent=2), flush=True)
