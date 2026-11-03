"""Read-only T006 evidence recheck after the external verifier capacity error."""
import argparse
import csv
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time

import numpy as np
from PIL import Image

from msr_lab.provenance import run_directory, sha256, write_json


def rows(path):
    with Path(path).open() as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    root = Path.cwd()
    raw = root / '.codex-orchestrator/verification/T006-attempt2'
    checkout = root / '.qa/t006-attempt2-checkout'
    analysis = Path('results/v3/t006-exploratory-20261102T132947Z')
    originals = {str(p): sha256(p) for folder in ('results', 'demo', 'reports')
                 for p in sorted(Path(folder).rglob('*')) if p.is_file()}
    queue_hash = sha256('.codex-orchestrator/queue.json')
    env = dict(os.environ, PATH=str(root / '.venv/bin') + os.pathsep + os.environ['PATH'],
               PYTHON='python', PYTHONPATH='src', PYTHONDONTWRITEBYTECODE='1',
               OMP_NUM_THREADS='4', MKL_NUM_THREADS='4')
    exports = []

    def export(source, target):
        data = source.read_bytes()
        saved = data
        try:
            content = data.decode('utf-8')
        except UnicodeDecodeError:
            pass
        else:
            for prefix, replacement in [(str(checkout), '$CHECKOUT'), (str(root), '$REPO'),
                                        (str(Path.home()), '$HOME'),
                                        (str(Path(sys.base_prefix).resolve()), '$PYTHON_RUNTIME'),
                                        (sys.base_prefix, '$PYTHON_RUNTIME')]:
                content = content.replace(prefix, replacement)
            saved = content.encode('utf-8')
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(saved)
        exports.append(dict(path=str(target), raw_sha256=hashlib.sha256(data).hexdigest(),
                            export_sha256=hashlib.sha256(saved).hexdigest(), changed=data != saved))

    command = f'PYTHONPATH=src python {Path(__file__).relative_to(root)} --out {args.out}'
    with run_directory(args.out, command, seed=[203, 1203, 2203],
                       kind='exploratory_existing_validation_verification',
                       packages=['numpy', 'pytest', 'pytest-cov', 'ruff', 'torch', 'Pillow']) as record:
        shutil.copyfile(__file__, args.out / 'verify_t006.py')
        record.update(analysis_run=str(analysis), device='cpu', new_inference=False,
                      test_consumed=False, commands=[], paths=[str(args.out), str(analysis)])
        # Preserve the infrastructure failure evidence without rewriting the prior verifier log.
        verifier_log = Path('.codex-orchestrator/logs/0012-verifier-T006.log')
        errors = [line for line in verifier_log.read_text().splitlines()
                  if 'temporarily at capacity' in line or 'failed to record rollout items' in line]
        assert errors and any('temporarily at capacity' in line for line in errors)
        write_json(args.out / 'verifier_retry_reason.json', dict(
            prior_log=str(verifier_log), prior_log_sha256=sha256(verifier_log), error_lines=errors,
            reason='External verifier model-capacity/session error; no valid verdict was written.',
            action='Recheck delivered artifacts and CPU checks; no duplicate inference or analysis run.'))
        export(raw / 'initial-state.log', args.out / 'initial-state.log')
        export(raw / 'ci-before.json', args.out / 'ci_source_commit.json')
        ci = json.loads((raw / 'ci-before.json').read_text())
        assert any(r['headSha'] == record['commit'] and r['conclusion'] == 'success' for r in ci)
        pr = json.loads((raw / 'pr-before.json').read_text())
        assert pr['isDraft'] and pr['state'] == 'OPEN' and pr['headRefName'] == 'research-v2'
        write_json(args.out / 'pr_state.json', {k: v for k, v in pr.items() if k != 'body'})
        run = json.loads((analysis / 'run.json').read_text())
        for key in ('commit', 'command', 'versions', 'hardware', 'seed', 'paths',
                    'elapsed_seconds', 'started_utc', 'ended_utc'):
            assert run.get(key) is not None, key
        assert run['status'] == 'completed' and run['elapsed_seconds'] > 0
        wall = (datetime.fromisoformat(run['ended_utc']) - datetime.fromisoformat(run['started_utc'])).total_seconds()
        assert wall > 0 and abs(wall - run['elapsed_seconds']) < 1
        assert run['device'] == 'cpu' and not run['new_inference'] and not run['test_consumed']
        assert run['seed'] == [203, 1203, 2203] and run['bootstrap_repeats'] == 10000
        assert run['kind'].startswith('exploratory') and run['script_sha256'] == sha256('scripts/v3/explore_validation.py')
        assert all(not Path(p).is_absolute() and '..' not in Path(p).parts for p in run['paths'])
        assert all(sha256(p) == h and 'pilot_test' not in p for p, h in run['source_hashes'].items())
        source = rows('results/pilot_validation/scores.csv')
        assert {r['split'] for r in source} == {'validation'}
        scores = {(r['clip_id'], r['method']): r for r in source}
        cases = rows(analysis / 'failure_cases.csv')
        assert len(cases) == 12 and len({c['clip_id'] for c in cases}) == 12
        assert cases[0]['clip_id'] == '215_DT0'
        deltas = [float(c['full_minus_base_db']) for c in cases]
        assert deltas == sorted(deltas)
        assert sum(c['classification'] == 'negative_delta' for c in cases) == 8
        assert sum(c['classification'] == 'nonnegative_comparison_case' for c in cases) == 4
        for case in cases:
            assert case['analysis'].startswith('exploratory')
            for key in ('feature_csv', 'feature_plot', 'case_note'):
                assert (analysis / case[key]).stat().st_size > 0
            with Image.open(analysis / case['feature_plot']) as img:
                img.verify()
            assert 'Exploratory' in (analysis / case['case_note']).read_text()
            assert case['spectrogram_status'] == 'not_run_saved_WAVs_unavailable'
            for feature in rows(analysis / case['feature_csv']):
                original = scores[case['clip_id'], feature['method']]
                assert source[int(feature['source_line']) - 2] == original
                for key in ('si_sdr_db', 'snr_db', 'lsd_db', 'output_peak', 'target_rms'):
                    assert float(feature[key]) == float(original[key])
            expected = float(scores[case['clip_id'], 'full']['si_sdr_db']) - float(scores[case['clip_id'], 'base']['si_sdr_db'])
            assert abs(expected - float(case['full_minus_base_db'])) < 1e-12
        assert 'fewer than ten negative' in (analysis / 'REPORT.md').read_text()
        paired = rows(analysis / 'paired_deltas.csv')
        assert len(paired) == 60
        for p in paired:
            left, right = p['contrast'].split('-')
            expected = float(scores[p['clip_id'], left]['si_sdr_db']) - float(scores[p['clip_id'], right]['si_sdr_db'])
            assert abs(expected - float(p['delta_si_sdr_db'])) < 1e-12
        loo = rows(analysis / 'leave_one_clip_out.csv')
        assert len(loo) == 120
        for row in loo:
            eligible = [float(p['delta_si_sdr_db']) for p in paired if p['contrast'] == row['contrast']
                        and (row['condition'] == 'ALL' or p['condition'] == row['condition'])
                        and p['clip_id'] != row['omitted_clip']]
            assert len(eligible) == int(row['n_remaining'])
            assert abs(statistics.mean(eligible) - float(row['mean_delta_db'])) < 1e-12
        seeds = rows(analysis / 'seed_sensitivity.csv')
        assert len(seeds) == 120 and {int(r['seed']) for r in seeds} == {203, 1203, 2203}
        for row in seeds:
            selected = [p for p in paired if p['contrast'] == row['contrast']
                        and (row['condition'] == 'ALL' or p['condition'] == row['condition'])]
            key = 'clip_id' if row['resampling_unit'] == 'clip_label' else 'proxy_group'
            groups = sorted({p[key] for p in selected})
            means = np.array([statistics.mean(float(p['delta_si_sdr_db']) for p in selected if p[key] == g) for g in groups])
            rng = np.random.default_rng(int(row['seed']))
            boot = means[rng.choice(len(means), size=(10000, len(means)), replace=True)].mean(axis=1)
            low, high = np.quantile(boot, [.025, .975])
            assert int(row['repeats']) == 10000 and int(row['n_units']) == len(groups)
            assert abs(float(row['ci_low_db']) - low) < 1e-12
            assert abs(float(row['ci_high_db']) - high) < 1e-12
            assert abs(float(row['mean_delta_db']) - means.mean()) < 1e-12
            assert abs(float(row['fraction_bootstrap_means_above_zero']) - np.mean(boot > 0)) < 1e-12
        for name, original in [('215_DT0_spectra.csv', 'results/v2/failure-audit/spectra.csv'),
                               ('215_DT0_projection.csv', 'results/v2/failure-diagnostics-20261102/metrics.csv'),
                               ('215_DT0_bands.csv', 'results/v2/failure-diagnostics-20261102/bands.csv')]:
            copied = rows(analysis / name)
            assert all(r.pop('analysis').startswith('exploratory') for r in copied)
            assert copied == rows(original)
        print('Read-only artifact audit PASS: 12 cases, 120 leave-one-out rows, 120 seeded intervals.', flush=True)
        with (raw / 'clone.log').open('x') as stream:
            clone = subprocess.run(['git', 'clone', '--quiet', '--shared', '--branch', 'orchestrator-sc203',
                                    str(root), str(checkout)], stdout=stream, stderr=subprocess.STDOUT)
        assert clone.returncode == 0
        fast, ready = Path(str(args.out) + '-fast'), Path(str(args.out) + '-readiness')
        commands = [('make-test', ['make', 'test'], 0),
                    ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)], 0),
                    ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)], 2),
                    ('exclusive-output', ['python', 'scripts/v3/explore_validation.py', '--out', str(analysis)], 1)]
        for label, cmd, expected in commands:
            start = time.perf_counter()
            with (raw / (label + '.log')).open('x') as stream:
                result = subprocess.run(cmd, cwd=checkout, env=env, stdout=stream, stderr=subprocess.STDOUT, timeout=900)
            elapsed = time.perf_counter() - start
            record['commands'].append(dict(command=cmd, label=label, exit_code=result.returncode,
                                           expected_exit_code=expected, elapsed_seconds=elapsed))
            export(raw / (label + '.log'), args.out / (label + '.log'))
            print(label, 'exit', result.returncode, 'seconds', elapsed, flush=True)
            assert result.returncode == expected
            if label == 'make-test':
                export(checkout / '.qa/coverage.json', args.out / 'make_test_coverage.json')
        assert all(sha256(p) == sha256(checkout / p) for p in analysis.rglob('*') if p.is_file())
        for folder in (fast, ready):
            folder.mkdir(parents=True, exist_ok=False)
            for p in sorted((checkout / folder).rglob('*')):
                if p.is_file():
                    export(p, folder / p.relative_to(checkout / folder))
        coverage = json.loads((args.out / 'make_test_coverage.json').read_text())['totals']['percent_covered']
        assert coverage >= 90
        rubric = {r['id']: r['status'] for r in rows(fast / 'rubric_status.csv')}
        current = {p: sha256(p) for p in originals}
        changed = [p for p in originals if current[p] != originals[p]]
        assert not changed and queue_hash == sha256('.codex-orchestrator/queue.json')
        write_json(args.out / 'preserved_files_before.json', originals)
        write_json(args.out / 'preserved_files_after.json', current)
        with (args.out / 'preserved-files.diff').open('x') as stream:
            diff = subprocess.run(['diff', '-u', str(args.out / 'preserved_files_before.json'),
                                   str(args.out / 'preserved_files_after.json')], stdout=stream, stderr=subprocess.STDOUT)
        assert diff.returncode == 0
        acceptance = dict(evaluated_commit=record['commit'], analysis='exploratory_only',
            criteria=[dict(criterion='Fresh original v3 analysis run with complete provenance and clock duration', status='PASS',
                           evidence=str(analysis / 'run.json'), elapsed_seconds=run['elapsed_seconds']),
                      dict(criterion='At least ten reviewed cases with evidence or documented fewer negative failures', status='PASS',
                           reviewed_cases=len(cases), negative_cases=8, nonnegative_comparisons=4, includes_215_DT0=True,
                           evidence=str(analysis / 'failure_cases.csv')),
                      dict(criterion='No existing results modified', status='PASS', preserved_files=len(originals),
                           changed_files=changed, manifest_diff_exit=diff.returncode)],
            leave_one_clip_out_rows_verified=len(loo), seeded_intervals_independently_verified=len(seeds),
            seeds=[203, 1203, 2203], repeats=10000, seed_scope='Monte Carlo bootstrap only; no replicated inference',
            limitation='Saved WAVs unavailable; scalar features for every case and archived spectra/projection for 215_DT0. New spectrograms not run.',
            software_status='PASS', coverage_percent=coverage, rubric=rubric, research_status='CHƯA DONE',
            all_pass_claimed=False, queue_unchanged=True, source_commit_ci='success',
            analysis_run_repeated=False, new_inference=False, test_consumed=False,
            note='Required regression tests read historical test CSVs; this task analysis verification uses validation inputs only.')
        write_json(args.out / 'acceptance_check.json', acceptance)
        write_json(args.out / 'log_export.json', dict(policy='Only absolute path prefixes replaced in new exports; raw logs preserved.', files=exports))
        record.update(task_acceptance='PASS', research_status='CHƯA DONE', preserved_files=len(originals),
                      coverage_percent=coverage, queue_unchanged=True)
        print('Acceptance criteria PASS; preserved', len(originals), 'files; coverage', coverage, flush=True)
        print('Research CHƯA DONE:', json.dumps(rubric), flush=True)
    print(args.out, flush=True)


if __name__ == '__main__':
    main()
