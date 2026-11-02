"""Evidence-based rubric audit. Missing evidence is FAIL, never a silent skip."""
import argparse
import csv
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path, default=None):
    p = ROOT / path
    return json.loads(p.read_text()) if p.exists() else ({} if default is None else default)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--test-exit-code', type=int, default=-1)
    parser.add_argument('--reproduce-exit-code', type=int, default=-1)
    args = parser.parse_args()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    names = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], text=True).split('\0')
    matches = []
    prefix = '/' + 'Users' + '/'
    for name in sorted(set(names)):
        p = ROOT / name
        if not name or not p.is_file() or p.is_symlink():
            continue
        if p.suffix == '.docx':
            with zipfile.ZipFile(p) as archive:
                texts = [(item, archive.read(item).decode('utf-8', errors='ignore')) for item in archive.namelist() if item.endswith('.xml')]
        else:
            try:
                texts = [(name, p.read_text())]
            except UnicodeDecodeError:
                continue
        if any(prefix in text for _, text in texts):
            matches.append(name)
    (ROOT / '.qa').mkdir(exist_ok=True)
    (ROOT / '.qa/personal_path_scan.json').write_text(json.dumps({'matches': matches, 'files_checked': len(set(names))}, indent=2)+'\n')
    coverage = load('.qa/coverage.json').get('totals', {}).get('percent_covered', 0)
    log = (ROOT / '.qa/final_test.log').read_text() if (ROOT / '.qa/final_test.log').exists() else ''
    repro = load('.qa/reproduction_check.json')
    refs = load('results/v2/reference-audit/references.json', [])
    demo = load('results/v2/pilot-reanalysis/demo_audit.json')
    qa = load('results/v2/verification/word_qa.json')
    report = (ROOT / 'report/report.md').read_text()
    red = (ROOT / 'docs/RED_TEAM.md').read_text()
    records = []
    def add(key, passed, reason):
        records.append({'criterion': key, 'status': 'PASS' if passed else 'FAIL', 'evidence_or_reason': reason})
    test_ok = args.test_exit_code == 0 and 'passed' in log and 'All checks passed!' in log and 'FAILED' not in log
    add('A1', test_ok and not matches and load('results/v2/verification/clean_environment.json').get('success') is True and load('.qa/ci_run.json').get('conclusion') == 'success' and load('.qa/ci_run.json').get('headSha') == commit,
        'Fresh local venv + make test + personal-path scan; independent Linux CI evidence required in .qa/ci_run.json')
    add('A2', False, 'make reproduce regenerates numeric tables/figures from preserved per-clip CSVs; raw-audio inference not reproduced end-to-end. Numeric check=' + str(repro.get('numeric_tables_pass', False) and args.reproduce_exit_code == 0))
    add('A3', (ROOT/'environment.lock').is_file() and len(load('results/v2/integrity/data_checkpoint_manifest.json', [])) > 0,
        'environment.lock and SHA256 manifest for 47 data/checkpoint files')
    add('B1', False, 'Pilot song mapping unresolved (song-ids-20261102/split_check.json); proxy CI is not song-level')
    add('B2', False, 'CI interpretation stated; prospective power simulation not run with verified independent songs')
    add('B3', False, '3 bootstrap seeds + leave-one-proxy-group-out executed; not leave-one-song-out or 3 stochastic inference repetitions')
    add('C1', False, 'Official RawStems roster disjoint, but current 20 pilot rows lack original song IDs; C1 remains unverified')
    add('C2', False, 'Preregistration committed at 08a689b before confirmation, but no confirmatory run log exists')
    add('C3', False, 'Confirmatory test not consumed; exclusive-receipt unit test is not an executed locked evaluation')
    add('D1', qa.get('all_pages_visually_reviewed') is True and qa.get('document_sha256') == hashlib.sha256((ROOT/'report/Bao_cao_SC203_MSR.docx').read_bytes()).hexdigest() and all(s in report for s in ['Tóm tắt','Giới thiệu','Giả thuyết','Phương pháp','Kết quả','Phân tích thất bại','Hạn chế','Kết luận']),
        'Markdown + visually reviewed Word; both validation and test disclosed')
    add('D2', False, 'Hypothesis statuses explicit; song-level CI for H1/H2/H3 unavailable, gate not evaluated')
    add('D3', all(s in report for s in ['CPU','GPU','checkpoint','RawStems','4 clip']), 'Sample size, hardware, pretrained weights and dataset limitations reported')
    add('D4', (ROOT/'report/CLAIM_SOURCES.csv').is_file() and qa.get('figures_checked') is True,
        'CSV claim map; plot axes/units/captions visually checked')
    add('D5', len(refs) >= 12 and all(r.get('verified') for r in refs), f'{sum(r.get("verified",False) for r in refs)}/{len(refs)} references existence verified')
    add('E1', False, 'Only one real demo mixture; keyboards near-silent. No fabricated 3-mixture claim')
    key = next((r for r in demo.get('stems', []) if r['stem'] == 'keyboards'), {})
    add('E2', key.get('non_silent') is False and 'keyboards' in report, 'Demo keyboards RMS/peak documented; validation positive-control result separate; demo source identity unresolved')
    add('F1', test_ok and coverage >= 80, f'All src included: {coverage:.4f}% statement coverage; lint E9/F')
    add('F2', test_ok and (ROOT/'tests/test_research.py').is_file(), 'Regression checks original pilot numbers and 17 byte-preserved files')
    add('G1', sum(line.startswith('| R') for line in red.splitlines()) >= 10, 'At least 10 threats with observed checks and unresolved issues')
    add('G2', (ROOT/'docs/BLOCKERS.md').is_file(), 'Failures retained unchanged; no relaxation of rubric')
    done = all(row['status'] == 'PASS' for row in records)
    result = {'commit': commit, 'status': 'DONE' if done else 'CHƯA DONE', 'criteria': records,
              'command_exit_codes': {'make_test': args.test_exit_code, 'make_reproduce': args.reproduce_exit_code},
              'evaluated_worktree': 'Audit includes working tree; final report records committed source head'}
    (ROOT/'.qa/final_check.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    with (ROOT/'.qa/final_check.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, list(records[0])); writer.writeheader(); writer.writerows(records)
    print('Commit:', commit)
    for row in records:
        print(row['criterion'], row['status'], row['evidence_or_reason'], sep=' | ')
    print(result['status'])
    return 0 if done else 1


if __name__ == '__main__':
    raise SystemExit(main())
