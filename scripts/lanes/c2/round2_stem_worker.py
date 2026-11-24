"""Compare frozen round-two vocal recovery using C3 scores on private CPU Kaggle."""
import csv
import json
from pathlib import Path
import sys
import tempfile
from time import monotonic


def write_stem_results(stage, output, rows, result):
    stage.mkdir()
    with (stage / 'paired_stems.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    stage.rename(output)


def main_round2_stem(spec, files):
    started = monotonic()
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

        def compare(grids):
            arms = ['S', target]
            curves = {}
            for name, grid in grids.items():
                arms.extend(arm for arm in grid if arm not in arms)
                strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
                curves[name] = ([arms.index(arm) for arm in grid], strengths)
            panel = measured_panel([(root / 'distances.jsonl', set(arms))], root / 'pq.csv', arms, root / 'request.json')
            n = len(panel[0])
            return summarize(panel, arms, curves, draws(n) if n > 1 else [], SEED, crossing_fractions, target_arms=[target])

        if 'joint_grids' in spec:
            rows = compare(spec['joint_grids'])
            expected = {(ref, model) for ref in (*spec['joint_grids'], 'joint') for model in MODELS}
            if len(rows) != len(expected) or {(r['reference'], r['model']) for r in rows} != expected:
                raise ValueError('Incomplete joint comparison of the two ablations')
            for row in rows:
                row['comparison'] = 'matched_pq'
                row['target_distance'] = row.pop('e3_distance')
                row['control_distance'] = row.pop('matched_control_distance')
            joint = [r for r in rows if r['reference'] == 'joint']
            first = joint[0]
            if first['n_sources'] != spec['grid_sources'] or first['draws_both'] != first['supported_draws']:
                raise ValueError('Joint support differs from the common grids or the paired draws')
            result = {key: first[key] for key in ('n_sources', 'n_pairs', 'draws', 'seed', 'target_mix_pq',
                                                  'supported_draws', 'missing_draws', 'all_three_closer_draws',
                                                  'first_control', 'second_control', 'draws_first_only',
                                                  'draws_second_only', 'draws_both', 'draws_neither')}
            result.update(status='COMPLETE_ROUND2_JOINT_STEM_COMPARISON', control='both', selected_arm=target,
                          selected_w=spec['selected_w'], fixed_sources=spec['fixed_sources'],
                          matched_grid_sources=spec['grid_sources'], eligible_sources=first['target_sources'],
                          eligible_pairs=first['target_pairs'], freeze_commit=spec['freeze_commit'],
                          target_release=spec['target_release'], control_release=[spec['c3_commit'], spec['c3_output']],
                          stem_releases=spec['stem_releases'], w0_reuse_by_control=spec['w0_reuse_by_control'],
                          recovery_gain={r['model']: r['recovery_gain'] for r in joint}, wall_s=monotonic() - started)
            write_stem_results(root / 'results', output, rows, result)
            return

        name = spec['contrast']
        rows, modes = [], {'same_w'}
        if spec['grid_sources']:
            rows = compare({name: spec['control_grid']})
            modes.add('matched_pq')
        if spec['fixed_sources'] > spec['grid_sources']:
            # Preserve the same-w estimate on the matched cohort as well as the one using all fixed pairs.
            for row in rows:
                if row['comparison'] == 'same_w':
                    row['comparison'] = 'same_w_on_matched_sources'
                    modes.add(row['comparison'])
            fixed = compare({name: [spec['same_w_control']]})
            rows.extend(r for r in fixed if r['comparison'] == 'same_w')
        expected = {(mode, model) for mode in modes for model in MODELS}
        if len(rows) != len(expected) or {(r['comparison'], r['model']) for r in rows} != expected:
            raise ValueError('Incomplete separator output for the available cohorts')
        coverage = {r['comparison']: dict(n_sources=r['n_sources'], n_pairs=r['n_pairs'],
                                          draws=r['draws'], seed=r['seed']) for r in rows}
        if (coverage['same_w']['n_sources'] != spec['fixed_sources']
                or coverage.get('matched_pq', {}).get('n_sources', 0) != spec['grid_sources']):
            raise ValueError('Measured source coverage differs from the packed records')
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
        result['wall_s'] = monotonic() - started
        write_stem_results(root / 'results', output, rows, result)
