"""Run the released xband comparisons on private Kaggle using C3's scored variants."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def install_xband_files(root, files):
    for name, body in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)


def main_round2_xband(spec, files):
    output = Path.cwd() / 'round2-xband'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        install_xband_files(root, files)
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


def main_round2_xband_panel(spec, files):
    """Retain the source denominators and strongest panel-PQ crossings from the original C2 analysis."""
    output = Path.cwd() / 'round2-xband-panel'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        install_xband_files(root, files)
        tables = root / 'tables'
        tables.mkdir()
        selected = {}
        for analysis in spec['comparisons']:
            path = tables / (analysis['name'] + '.csv')
            panel = root / 'panel.csv'
            with path.open('w', newline='') as stream:
                subprocess.run([sys.executable, '-B', root / 'scripts/lanes/c2/xband_panel_contribution.py',
                                panel, panel, '--c3-root', root, '--scores', root / 'xband.csv',
                                '--families', analysis['target'], analysis['control']], stdout=stream, check=True)
            with path.open(newline='') as stream:
                rows = list(csv.DictReader(stream))
            panels = {'DEV_FIT32': (32, 224), 'FOCUS_union': (28, 140), 'vocal_panel': (17, 119)}
            expected = {(scope, w, comparison, metric) for scope in panels for w in (0, .25, .5, .75, 1)
                        for comparison, metrics in [('same_w', ('pq','mel_ssim','mmsnr')),
                                                     ('matched_pq', ('mel_ssim','mmsnr'))] for metric in metrics}
            measured = {(r['scope'], float(r['target_w']), r['comparison'], r['metric']) for r in rows}
            if len(rows) != len(expected) or measured != expected or any(
                    (int(r['n_sources']), int(r['n_pairs'])) != panels[r['scope']]
                    or int(r['xband_pairs']) + int(r['remaining_pairs']) != int(r['n_pairs']) for r in rows):
                raise ValueError('Incomplete xband partition across the three development panels')
            focus = [r for r in rows if r['scope'] == 'FOCUS_union' and r['comparison'] == 'matched_pq'
                     and float(r['target_w']) == analysis['w']]
            if (len(focus) != 2 or {r['metric'] for r in focus} != {'mel_ssim','mmsnr'}
                    or any((int(r['n_sources']), int(r['xband_pairs']), int(r['remaining_pairs'])) != (28, 9, 131)
                           for r in focus)):
                raise ValueError('Expected both matched fidelity contributions on the locked FOCUS panel')
            selected[analysis['name']] = {r['metric']: dict(supported=int(r['supported_draws']),
                xband=float(r['xband_contribution']) if r['xband_contribution'] else None,
                remaining=float(r['remaining_contribution']) if r['remaining_contribution'] else None) for r in focus}
        result = dict(status='COMPLETE_ROUND2_XBAND_PANEL', n_sources=32, n_pairs=224,
                      focus_contributions=selected, freeze_commit=spec['freeze_commit'],
                      score_commit=spec['score_commit'], unavailable_controls=spec['unavailable_controls'])
        (tables / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        tables.rename(output)
