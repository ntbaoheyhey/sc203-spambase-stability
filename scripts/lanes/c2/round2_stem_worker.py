"""Run the individual round-two vocal comparison from independent C3 scores on private CPU Kaggle."""
import csv
import json
from pathlib import Path
import sys
import tempfile


def main_round2_stem(spec, files):
    output = Path.cwd() / 'round2-stem'
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp)
        for name, body in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body)
        sys.path[:0] = [str(root / 'scripts/lanes/c2'), str(root / 'src/lanes/c3')]
        from compare_vocal_matched_pq import summarize
        from compare_vocal_operating_points import MODELS, measured_panel
        from devfit32_tables_v34 import DRAWS, SEED, draws
        from matched_power_v34 import crossing_fractions

        if (DRAWS, SEED) != (spec['draws'], spec['seed']):
            raise ValueError('C3 source draws differ from those registered for the candidate')
        target = spec['selected_arm']
        name = spec['contrast']

        def compare(grid):
            arms = ['S', target, *grid]
            strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
            curves = {name: ([arms.index(arm) for arm in grid], strengths)}
            panel = measured_panel([(root / 'distances.jsonl', set(arms))], root / 'pq.csv', arms, root / 'request.json')
            n = len(panel[0])
            return summarize(panel, arms, curves, draws(n) if n > 1 else [], SEED, crossing_fractions, target_arms=[target])

        rows, modes = [], {'same_w'}
        if spec['grid_sources']:
            rows = compare(spec['control_grid'])
            modes.add('matched_pq')
        if spec['fixed_sources'] > spec['grid_sources']:
            # Preserve the same-w estimate on the matched cohort as well as the one using all fixed pairs.
            for row in rows:
                if row['comparison'] == 'same_w':
                    row['comparison'] = 'same_w_on_matched_sources'
                    modes.add(row['comparison'])
            fixed = compare([spec['same_w_control']])
            rows.extend(r for r in fixed if r['comparison'] == 'same_w')
        expected = {(mode, model) for mode in modes for model in MODELS}
        if len(rows) != len(expected) or {(r['comparison'], r['model']) for r in rows} != expected:
            raise ValueError('Incomplete separator output for the available cohorts')
        coverage = {r['comparison']: dict(n_sources=r['n_sources'], n_pairs=r['n_pairs'],
                                          draws=r['draws'], seed=r['seed']) for r in rows}
        if (coverage['same_w']['n_sources'] != spec['fixed_sources']
                or coverage.get('matched_pq', {}).get('n_sources', 0) != spec['grid_sources']):
            raise ValueError('Measured source coverage differs from the packed records')
        stage = root / 'results'
        stage.mkdir()
        with (stage / 'paired_stems.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        result = dict(status='COMPLETE_ROUND2_STEM_COMPARISON', control=spec['control'], selected_arm=target,
                      selected_w=spec['selected_w'], **coverage['same_w'], coverage=coverage,
                      eligible_sources=rows[0]['target_sources'], eligible_pairs=rows[0]['target_pairs'],
                      matched_grid_sources=spec['grid_sources'], freeze_commit=spec['freeze_commit'], target_release=spec['target_release'],
                      control_release=[spec['c3_commit'], spec['c3_output']], stem_releases=spec['stem_releases'],
                      recovery_gain={
                          mode: {r['model']: r['recovery_gain'] for r in rows if r['comparison'] == mode}
                          for mode in sorted(modes)})
        if 'w0_reuse' in spec:
            result['w0_reuse'] = spec['w0_reuse']
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(output)
