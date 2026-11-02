"""Real T006 acceptance checks, commands and immutable-baseline comparison."""
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import time

from PIL import Image, ImageOps, ImageDraw

sys.path.insert(0, 'src')
from msr_lab.provenance import run_directory, write_json, sha256

root = Path.cwd()
base = Path('.codex-orchestrator/verification/T006')
analysis = Path((base/'analysis-dir.txt').read_text().strip())
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
out = Path('results/v3/t006-verification-'+stamp)
fast, ready = Path(str(out)+'-fast'), Path(str(out)+'-readiness')
checkout = root/'.qa/t006-checkout'
originals = json.loads((base/'preserved-before.json').read_text())
env = dict(os.environ, PATH=str(root/'.venv/bin')+os.pathsep+os.environ['PATH'], PYTHON='python', PYTHONPATH='src')
exports = []
(base/'verification-dir.txt').write_text(str(out)+'\n')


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
    exports.append(dict(path=str(destination), raw_sha256=hashlib.sha256(raw).hexdigest(),
                        export_sha256=hashlib.sha256(data).hexdigest(), changed=raw != data))


def read_csv(path):
    return list(csv.DictReader(Path(path).open()))


with run_directory(out, 'PYTHONPATH=src python '+str(base/'verify_t006.py'), seed=203,
                   kind='exploratory_validation_acceptance', packages=['pytest', 'pytest-cov', 'ruff', 'torch']) as record:
    record.update(evaluated_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=checkout, text=True).strip(),
                  isolated_checkout='.qa/t006-checkout', commands=[], confirmation_open=False, test_audio_consumed=False)
    shutil.copyfile(__file__, out/'verify_t006.py')
    commands = [('make-test', ['make', 'test'], 0, checkout),
                ('final-check-fast', ['sh', 'scripts/final_check.sh', '--fast', '--out', str(fast)], 0, checkout),
                ('preflight', ['python', 'scripts/v3/preflight.py', '--out', str(ready)], 2, checkout),
                ('exclusive-output', ['python', 'scripts/v3/explore_validation.py', '--out', str(analysis)], 1, root)]
    analysis_hashes = {str(p): sha256(p) for p in analysis.rglob('*') if p.is_file()}
    for label, command, expected, cwd in commands:
        start = time.perf_counter()
        with (base/(label+'.log')).open('x') as stream:
            result = subprocess.run(command, cwd=cwd, env=env, stdout=stream, stderr=subprocess.STDOUT)
        elapsed = time.perf_counter()-start
        record['commands'].append(dict(label=label, command=command, exit_code=result.returncode,
                                       expected_exit_code=expected, elapsed_seconds=elapsed))
        export(base/(label+'.log'), out/(label+'.log'))
        print(label, 'exit', result.returncode, 'seconds', elapsed, flush=True)
        assert result.returncode == expected
        if label == 'make-test':
            export(checkout/'.qa/coverage.json', out/'make_test_coverage.json')
    for folder in (fast, ready):
        (root/folder).mkdir(parents=True, exist_ok=False)
        for source in sorted((checkout/folder).rglob('*')):
            if source.is_file():
                export(source, folder/source.relative_to(checkout/folder))
    for name in ('analysis.log', 'analysis-summary.log', 'initial-state.log', 'precommit-test.log'):
        export(base/name, out/name)
    current = {p: sha256(p) for p in originals}
    changed = [p for p in originals if current[p] != originals[p]]
    write_json(out/'preserved_files_before.json', originals)
    write_json(out/'preserved_files_after.json', current)
    with (out/'preserved-files.diff').open('x') as stream:
        diff = subprocess.run(['diff', '-u', str(out/'preserved_files_before.json'), str(out/'preserved_files_after.json')],
                              stdout=stream, stderr=subprocess.STDOUT)
    run = json.loads((analysis/'run.json').read_text())
    required = ['commit', 'command', 'versions', 'hardware', 'seed', 'paths', 'elapsed_seconds', 'started_utc', 'ended_utc']
    assert all(run.get(k) is not None for k in required)
    assert run['status'] == 'completed' and run['elapsed_seconds'] > 0
    assert run['commit'] == record['evaluated_commit'] and run['seed'] == [203, 1203, 2203]
    assert not run['new_inference'] and not run['test_consumed'] and run['device'] == 'cpu'
    assert all(sha256(p) == h for p, h in run['source_hashes'].items())
    assert all('pilot_test' not in p for p in run['source_hashes'])
    cases = read_csv(analysis/'failure_cases.csv')
    assert len(cases) == 12 and len({r['clip_id'] for r in cases}) == 12
    assert cases[0]['clip_id'] == '215_DT0'
    assert [float(r['full_minus_base_db']) for r in cases] == sorted(float(r['full_minus_base_db']) for r in cases)
    assert sum(r['classification'] == 'negative_delta' for r in cases) == 8
    assert sum(r['classification'] == 'nonnegative_comparison_case' for r in cases) == 4
    scores = {(r['clip_id'], r['method']): r for r in read_csv('results/pilot_validation/scores.csv')}
    for case in cases:
        assert case['analysis'].startswith('exploratory')
        for key in ('feature_csv', 'feature_plot', 'case_note'):
            assert (analysis/case[key]).is_file() and (analysis/case[key]).stat().st_size > 0
        for feature in read_csv(analysis/case['feature_csv']):
            original = scores[case['clip_id'], feature['method']]
            for key in ('si_sdr_db', 'snr_db', 'lsd_db', 'output_peak', 'target_rms'):
                assert float(feature[key]) == float(original[key])
    paired = read_csv(analysis/'paired_deltas.csv')
    loo = read_csv(analysis/'leave_one_clip_out.csv')
    assert len(paired) == 60 and len(loo) == 120
    for row in loo:
        eligible = [float(p['delta_si_sdr_db']) for p in paired if p['contrast'] == row['contrast'] and
                    (row['condition'] == 'ALL' or p['condition'] == row['condition']) and p['clip_id'] != row['omitted_clip']]
        assert abs(statistics.mean(eligible)-float(row['mean_delta_db'])) < 1e-12
        assert len(eligible) == int(row['n_remaining'])
    seeds = read_csv(analysis/'seed_sensitivity.csv')
    assert len(seeds) == 120 and {int(r['seed']) for r in seeds} == {203, 1203, 2203}
    assert all(int(r['repeats']) == 10000 and r['analysis'].startswith('exploratory') for r in seeds)
    assert len(read_csv(analysis/'215_DT0_spectra.csv')) == 3075
    assert 'fewer than ten negative' in (analysis/'REPORT.md').read_text()
    analysis_unchanged = analysis_hashes == {str(p): sha256(p) for p in analysis.rglob('*') if p.is_file()}
    assert analysis_unchanged and not changed and diff.returncode == 0
    coverage = json.loads((out/'make_test_coverage.json').read_text())['totals']['percent_covered']
    assert coverage >= 90
    rubric = {r['id']: r['status'] for r in read_csv(fast/'rubric_status.csv')}
    acceptance = dict(analysis='exploratory_only', evaluated_commit=record['evaluated_commit'],
        criteria=[dict(criterion='Fresh v3 directory with commit, command, versions, real wall time', status='PASS',
                       evidence=str(analysis/'run.json'), elapsed_seconds=run['elapsed_seconds']),
                  dict(criterion='At least ten case reviews or documented fewer failures, with evidence', status='PASS',
                       reviewed_cases=12, negative_cases=8, nonnegative_comparisons=4, includes_215_DT0=True,
                       evidence=str(analysis/'failure_cases.csv'),
                       limitation='No saved WAVs; features and archived spectra used. New spectrograms not run.'),
                  dict(criterion='No pre-existing results modified', status='PASS', count=len(originals),
                       manifest_diff_exit=diff.returncode, changed_files=changed)],
        sensitivity=dict(contrasts=5, conditions=4, leave_one_clip_out_rows=len(loo), bootstrap_rows=len(seeds),
                         seeds=[203, 1203, 2203], resamples=10000, song_ids_verified=False),
        coverage_percent=coverage, rubric=rubric, research_status='CHƯA DONE',
        software_pass=True, analysis_files_unchanged_after_exclusive_output_check=analysis_unchanged,
        validation_only_analysis=True, new_audio_inference=False,
        note='Required software regression checks also read historical pilot-test CSVs; the new analysis does not.')
    write_json(out/'acceptance_check.json', acceptance)
    write_json(out/'log_export.json', dict(policy='Portable new log exports; raw logs unchanged locally.', files=exports))
    images = []
    for case in cases:
        original = Image.open(analysis/case['feature_plot']).convert('RGB')
        thumb = ImageOps.contain(original, (450, 300))
        canvas = Image.new('RGB', (450, 325), 'white')
        canvas.paste(thumb, (0, 25))
        ImageDraw.Draw(canvas).text((12, 5), 'Exploratory: '+case['clip_id'], fill='black')
        images.append(canvas)
    sheet = Image.new('RGB', (1350, 1300), 'white')
    for index, img in enumerate(images):
        sheet.paste(img, ((index % 3)*450, (index // 3)*325))
    sheet.save(out/'case_contact_sheet.png')
    record.update(task_acceptance='PASS', research_status='CHƯA DONE', baseline_files_preserved=len(originals),
                  analysis_run=str(analysis), coverage_percent=coverage)
print(out)
