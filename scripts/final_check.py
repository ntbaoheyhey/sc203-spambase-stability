"""Evidence-based v3 A-J audit. Fast success means software success only."""
import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

from msr_lab.provenance import git, run_directory, write_json
from msr_lab.path_audit import audit as audit_paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--fast', action='store_true')
    parser.add_argument('--out')
    parser.add_argument('--scan-paths', action='store_true',
                        help='Read-only audit of tracked absolute paths and disclosures')
    args = parser.parse_args()
    paths = audit_paths()
    if args.scan_paths:
        print(json.dumps(paths, indent=2))
        return 0 if paths['pass'] else 1
    out = Path(args.out or ('results/v3/check-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')))
    commit = git('rev-parse', 'HEAD')
    readiness = runpy.run_path('scripts/v3/preflight.py')['audit']()
    with run_directory(out, ' '.join(sys.argv), kind='rubric_and_software_audit', packages=['pytest', 'pytest-cov', 'ruff', 'torch']) as record:
        commands = [('tests', ['make', 'test', f'PYTHON={sys.executable}']),
                    ('reproduction', ['make', 'reproduce', f'PYTHON={sys.executable}']),
                    ('literature', [sys.executable, 'scripts/v3/check_literature.py'])]
        codes = {}
        for name, command in commands:
            with (out / f'{name}.log').open('w') as log:
                codes[name] = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT).returncode
            print(name, codes[name], flush=True)
        coverage_file = Path('.qa/coverage.json')
        coverage = json.loads(coverage_file.read_text())['totals']['percent_covered'] if coverage_file.exists() else 0
        if coverage_file.exists():
            shutil.copyfile(coverage_file, out/'coverage.json')
        write_json(out/'readiness.json', readiness)
        write_json(out/'path_audit.json', paths)
        software_ok = all(code == 0 for code in codes.values()) and coverage >= 90 and paths['pass']
        paper = {}
        if Path('scripts/v3/check_paper.py').is_file():
            paper = runpy.run_path('scripts/v3/check_paper.py')['audit']()
        write_json(out/'paper_audit.json', paper)
        rows = []
        def add(id, status, evidence):
            rows.append({'id': id, 'status': status, 'evidence': evidence, 'commit': commit})
        add('A', 'BLOCKED' if software_ok else 'FAIL',
            f'Software checks={codes}; coverage={coverage:.8f}%; paths_pass={paths["pass"]}; {out}; raw-inference reproduction and exact-HEAD CI receipt still required')
        add('B', 'BLOCKED', 'docs/DATA.md; docs/SONG_IDS.md; readiness.json: no eligible locked cohort or N_power')
        protocol_ok = readiness['checks'][0]['status'] == 'PASS'
        add('C', 'BLOCKED' if protocol_ok else 'FAIL', 'Protocol ancestry is recorded; no locked gate/cohort and no first-confirmation receipt to compare')
        add('D', 'FAIL' if paper.get('unsupported_claims') else 'BLOCKED', 'No verified-song confirmatory family16; paper claim scan: ' + str(paper.get('unsupported_claims', 'paper absent')))
        add('E', 'BLOCKED', 'No executed gate/base/always/oracle comparison on both models; fixture CV is software evidence only')
        add('F', 'PASS' if codes['literature'] == 0 else 'FAIL', f'{out}/literature.log; refs.bib and docs/LIT_LOG.md')
        add('G', 'PASS' if paper.get('numbers_pass') else 'FAIL', f'{out}/paper_audit.json; generated numerical tokens must match current CSVs')
        add('H', 'PASS' if paper.get('limitations_pass') else 'FAIL', 'paper/main.tex: sample size, underpowered, pretrained/no training, listening, synthetic versus real and contamination')
        add('I', 'BLOCKED', 'demo/verification.json; docs/KEYBOARDS_CONTROL.md: no verified gate-rescue demo; existing silence unresolved')
        add('J', 'PASS' if paper.get('build_qa_review_pass') else 'FAIL', f'{out}/paper_audit.json: PDF page limit, all-page visual QA and addressed self-review required')
        done = all(r['status'] == 'PASS' for r in rows)
        for path in [out/'rubric_status.csv', Path('results/rubric_status.csv')]:
            if path == Path('results/rubric_status.csv') and path.exists():
                shutil.copyfile(path, out/'previous_rubric_status.csv')
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
        record.update(command_exit_codes=codes, coverage_percent=coverage, software_pass=software_ok,
                      paths_pass=paths['pass'],
                      research_done=done, confirmation_open=False, mode='fast' if args.fast else 'full')
    for row in rows:
        print(row['id'], row['status'], row['evidence'], sep=' | ')
    if args.fast:
        print('SOFTWARE PASS; RESEARCH CHƯA DONE' if software_ok else 'SOFTWARE FAIL; RESEARCH CHƯA DONE')
        return 0 if software_ok else 1
    print('ALL PASS' if done else 'CHƯA DONE')
    return 0 if done else 1


if __name__ == '__main__':
    raise SystemExit(main())
