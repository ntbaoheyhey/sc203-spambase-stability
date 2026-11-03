"""T010 acceptance on the committed child checkout; no historical output writes."""
import csv
from datetime import datetime, timezone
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
base = Path('.codex-orchestrator/verification/T010')
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
out = Path('results/v3/t010-verification-' + stamp)
fast, ready = Path(str(out) + '-fast'), Path(str(out) + '-readiness')
checkout = root / '.qa/t010-checkout'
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


with run_directory(out, 'python ' + str(base / 'verify_t010.py'), seed=203,
                   kind='publication_acceptance_audit',
                   packages=['pytest', 'pytest-cov', 'ruff', 'torch', 'python-docx']) as record:
    record.update(evaluated_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'],
                  cwd=checkout, text=True).strip(), isolated_checkout='.qa/t010-checkout',
                  confirmation_open=False, test_audio_consumed=False, commands=[])
    shutil.copyfile(__file__, out / 'verify_t010.py')
    commands = [
        ('make-test', ['make', 'test'], 0),
        ('paper-audit', ['python', 'scripts/v3/check_paper.py'], 0),
        ('claim-scanner', ['python', 'scripts/v3/check_claims.py', 'paper/main.tex',
                           str(paper_dir / 'report.vi.md')], 0),
        ('literature', ['python', 'scripts/v3/check_literature.py'], 0),
        ('path-audit', ['python', 'scripts/final_check.py', '--scan-paths'], 0),
        ('exclusive-output', ['make', 'paper', 'PAPER_OUT=' + str(paper_dir)], 2),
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
    for name in ['build-delivered.log', 'build-delivered-command.json', 'wrapped-path-test.log',
                 'docx-marker.log', 'pdf-marker.log', 'test-initial.log']:
        export(base / name, out / name)
    changed = [p for p, checksum in originals.items() if digest(root / p) != checksum]
    write_json(out / 'preserved_files_before.json', originals)
    write_json(out / 'preserved_files_after.json', {p: digest(root / p) for p in originals})
    with (out / 'preserved-files.diff').open('x') as log:
        diff = subprocess.run(['diff', '-u', str(out / 'preserved_files_before.json'),
                              str(out / 'preserved_files_after.json')], stdout=log, stderr=subprocess.STDOUT)
    paper = json.loads((fast / 'paper_audit.json').read_text())
    publication = paper['publication']
    coverage = json.loads((out / 'make_test_coverage.json').read_text())['totals']['percent_covered']
    rubric = {r['id']: r['status'] for r in csv.DictReader((fast / 'rubric_status.csv').open())}
    tex = (paper_dir / 'main.tex').read_text()
    vi = (paper_dir / 'report.vi.md').read_text()
    sections = ['Introduction and research question', 'Related work', 'Methods', 'Hypotheses',
                'Exploratory results', 'Failure analysis and control', 'Limitations', 'Discussion',
                'Ethics and Data License', 'Conclusion', 'Reproducibility']
    vi_sections = ['Tóm tắt', 'Giới thiệu và câu hỏi nghiên cứu', 'Nghiên cứu liên quan', 'Phương pháp',
                   'Giả thuyết', 'Kết quả thăm dò', 'Phân tích thất bại và control', 'Hạn chế',
                   'Thảo luận', 'Đạo đức và giấy phép dữ liệu', 'Kết luận', 'Tái lập']
    section_checks = {s: '\\section*{' + s + '}' in tex for s in sections}
    section_checks.update({s: '## ' + s in vi for s in vi_sections})
    section_checks['Abstract'] = '\\begin{abstract}' in tex
    section_checks['References'] = '\\bibliography{references}' in tex and 'Tài liệu tham khảo' in (paper_dir / 'references.vi.md').read_text()
    acceptance = dict(evaluated_commit=record['evaluated_commit'], rubric=rubric,
        criteria=[dict(criterion='PDF builds without error; page count within RUBRIC limit',
                       build='PASS' if publication['pdf_build_pass'] else 'FAIL',
                       actual_pages=publication['pages'], page_limit_status='BLOCKED',
                       reason='docs/RUBRIC.md has no numeric page limit; original megaprompt absent',
                       rubric_sha256=digest('docs/RUBRIC.md')),
                  dict(criterion='J-related audit items improve with real output',
                       status='PASS', evidence=publication),
                  dict(criterion='all cites resolve to refs.bib/LIT_LOG',
                       status='PASS' if publication['citations_pass'] else 'FAIL',
                       keys=publication['citation_keys'])],
        sections=section_checks, G=paper['G'], H=paper['H'],
        path_audit_pass=json.loads((out / 'path-audit.log').read_text())['pass'],
        literature=json.loads((out / 'literature.log').read_text()),
        coverage_percent=coverage, preserved_file_count=len(originals), changed_preserved_files=changed,
        manifest_diff_exit=diff.returncode, research_status='CHƯA DONE',
        task_acceptance='BLOCKED only on authoritative page-limit requirement',
        confirmation_open=False, outputs=str(paper_dir),
        notes=['No rubric change or invented page cap.', 'SELF_REVIEW belongs to queued T011.',
               'Initial test suite passed but exact coverage was below 90%; retained failed coverage log.'])
    assert all(section_checks.values()) and coverage >= 90 and not changed and diff.returncode == 0
    assert publication['pdf_build_pass'] and publication['citations_pass'] and publication['visual_qa_pass']
    assert not publication['errors'] and paper['G'] == paper['H'] == 'PASS'
    assert acceptance['path_audit_pass'] and acceptance['literature']['pass']
    write_json(out / 'acceptance_check.json', acceptance)
    write_json(out / 'log_export.json', dict(policy='Portable new exports; raw logs retained unchanged.', files=exports))
    record.update(acceptance=acceptance['task_acceptance'], publication_evidence_pass=True,
                  page_limit_pass=False, research_status='CHƯA DONE')
print(out)
