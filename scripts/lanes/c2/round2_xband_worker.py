"""Run the released xband comparisons on private Kaggle using C3's scored variants."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main_round2_xband(spec, files):
    output = Path.cwd() / 'round2-xband'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        for name, body in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        tables = root / 'tables'
        tables.mkdir()
        selected = {}
        for analysis in spec['comparisons']:
            scores = root / 'xband.csv'
            common = ['--c3-root', root, '--scores', scores]
            if analysis['visqol']:
                common.extend(['--visqol-scores', scores])
            if analysis['control'] == 'blend':
                script = 'xband_matched_blend.py'
                args = [root / 'eq.csv', '--target-family', analysis['target'],
                        '--blend-request', root / 'blend.json']
                comparisons = {'matched_pq'}
            else:
                script = 'xband_matched_error.py'
                args = ['--families', analysis['target'], analysis['control']]
                comparisons = {'same_w', 'matched_pq'}
            path = tables / (analysis['name'] + '.csv')
            with path.open('w', newline='') as stream:
                subprocess.run([sys.executable, '-B', root / 'scripts/lanes/c2' / script, *common, *args],
                               stdout=stream, check=True)
            with path.open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            expected = {(w, c) for w in (0, .25, .5, .75, 1) for c in comparisons}
            if (len(rows) != len(expected) or {(float(r['target_w']), r['comparison']) for r in rows} != expected
                    or any((int(r['n_sources']), int(r['n_pairs']), int(r['draws'])) != (8, 9, 10000) for r in rows)):
                raise ValueError('Incomplete locked single-xband output for ' + analysis['name'])
            point, = [r for r in rows if float(r['target_w']) == analysis['w'] and r['comparison'] == 'matched_pq']
            selected[analysis['name']] = dict(target_w=analysis['w'], supported=int(point['supported_draws']),
                both_fidelities_higher=int(point['both_fidelities_higher_draws']),
                both_higher_and_cosine_error_higher=int(point['both_fidelities_higher_and_error_higher_draws']))
        result = dict(status='COMPLETE_ROUND2_XBAND', n_sources=8, n_pairs=9, xband_selected=selected,
                      freeze_commit=spec['freeze_commit'], score_commit=spec['score_commit'],
                      baseline_commit=spec['baseline_commit'], blend_commit=spec['blend_commit'],
                      unavailable_controls=spec['unavailable_controls'])
        (tables / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        tables.rename(output)
