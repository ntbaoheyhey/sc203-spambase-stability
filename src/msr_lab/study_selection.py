"""Development-only gate/power locks, reconstructed before a test claim."""
import json
import subprocess

import numpy as np

from .degradation import conditions
from .gate import predict, select_gate
from .statistics_v3 import complete_song_deltas, power_curve, family_summary
from .study_locks import (design, fingerprint, git, reference, require)


def portable(candidate):
    """Serialize fitted sklearn parameters as JSON, never executable pickle."""
    result = {'kind': candidate['kind'], 'value': candidate['value']}
    if 'models' not in candidate:
        return result
    result['models'] = []
    for model in candidate['models']:
        if isinstance(model, float):
            result['models'].append({'constant': model})
        elif candidate['kind'] == 'logistic':
            scaler, fit = model.named_steps['scale'], model.named_steps['model']
            result['models'].append({'mean': scaler.mean_.tolist(), 'scale': scaler.scale_.tolist(),
                                     'coef': fit.coef_[0].tolist(), 'intercept': float(fit.intercept_[0])})
        else:
            tree = model.tree_
            result['models'].append({'left': tree.children_left.tolist(), 'right': tree.children_right.tolist(),
                                     'feature': tree.feature.tolist(), 'threshold': tree.threshold.tolist(),
                                     'probability': (tree.value[:, 0, 1] / tree.value[:, 0].sum(axis=1)).tolist()})
    return result


def apply_gate(candidate, x):
    x = np.asarray(x, dtype=float)
    if candidate['kind'] in ('base', 'rule'):
        return predict(candidate, x)
    probabilities = []
    for model in candidate['models']:
        if 'constant' in model:
            probability = np.full(len(x), model['constant'])
        elif candidate['kind'] == 'logistic':
            z = ((x - model['mean']) / model['scale']) @ np.asarray(model['coef']) + model['intercept']
            from scipy.special import expit
            probability = expit(z)
        else:
            probability = []
            # sklearn trees coerce input to float32 before threshold comparison.
            for row in x.astype(np.float32):
                node = 0
                while model['left'][node] != -1:
                    node = model['left'][node] if row[model['feature'][node]] <= model['threshold'][node] else model['right'][node]
                probability.append(model['probability'][node])
        probabilities.append(probability)
    return np.mean(probabilities, axis=0) >= .5


def clips_for(manifest, stem, splits):
    clips = {}
    for row in manifest:
        if row['stem'] == stem and row['split'] in splits:
            clips.setdefault(row['song_id'], []).append(row['clip_id'])
    return clips


def endpoint_deltas(rows, manifest, config, *, splits, use_oof=False):
    endpoints, exclusions = {}, {}
    for model in config['separators']:
        for stem in config['stems']:
            subset = [r for r in rows if r['model'] == model and r['stem'] == stem and r['split'] in splits]
            for contrast in config['family']:
                data = []
                for row in subset:
                    scores = row['scores']
                    base, always = scores['base']['si_sdr_db'], scores['always']['si_sdr_db']
                    gate = (always if row['oof_selected_always'] else base) if use_oof else scores['gate']['si_sdr_db']
                    a, b = ((always, base) if contrast.startswith('always_') else
                            (gate, base if contrast == 'gate_minus_base_zero' else always))
                    data.append({k: row[k] for k in ('song_id', 'clip_id', 'condition', 'seed')} |
                                {'delta_db': None if a is None or b is None else a - b})
                values, missing = complete_song_deltas(data, clips_for(manifest, stem, splits),
                                                       [c['id'] for c in conditions(config)], config['seeds'])
                key = f'{model}/{stem}/{contrast}'
                endpoints[key] = {'song_deltas': values, 'null_db': .5 if contrast.endswith('_half') else 0.}
                exclusions[key] = missing
    return endpoints, exclusions


def development_rows(root, ref, manifest, config):
    bundle = reference(root, ref)
    run = reference(root, bundle['run'])
    require(run['kind'] == 'v3_development' and run['status'] == 'completed' and
            run['test_consumed'] is False and not run['working_tree_dirty'], 'Not a clean completed development run')
    require(run['design_sha256'] == fingerprint(design(config)), 'Development design mismatch')
    require(run['locks'] == {k: config[k] for k in ('cohort_lock', 'metric_tool_lock', 'device_lock')},
            'Development lock inputs differ')
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', run['commit'], 'HEAD'],
                           cwd=root, capture_output=True).returncode == 0,
            'Development source commit must be an ancestor')
    source_config = json.loads(git(root, 'show', run['commit'] + ':configs/research_v3.json'))
    require(design(source_config) == design(config) and
            all(source_config[k] == config[k] for k in ('cohort_lock', 'metric_tool_lock', 'device_lock')),
            'Development receipt differs from its committed config')
    require(not git(root, 'diff', run['commit'], 'HEAD', '--', 'src', 'scripts/v3', 'requirements-v3-gpu.txt'),
            'Executor changed since development; prospective review/new development required')
    rows_path = reference(root, bundle['observations'], as_json=False)
    rows = [json.loads(line) for line in rows_path.read_text().splitlines()]
    expected = {(r['song_id'], r['stem'], r['clip_id'], m, c['id'], seed)
                for r in manifest if r['split'] != 'test' for m in config['separators']
                for c in conditions(config) for seed in config['seeds']}
    indexed = {(r['song_id'], r['stem'], r['clip_id']): r for r in manifest}
    observed = set()
    for row in rows:
        key = tuple(row[k] for k in ('song_id', 'stem', 'clip_id', 'model', 'condition', 'seed'))
        require(key in expected and key not in observed, 'Development rows missing/duplicate/outside design')
        observed.add(key)
        require(row['split'] in ('train', 'validation') and row['split'] == indexed[key[:3]]['split'],
                'Power/gate input includes test or incorrect split')
        require(set(row['scores']) == set(config['graphs']), 'Development must run all ten graphs')
        require(len(row['features']) == 5 and np.isfinite(row['features']).all(), 'Invalid target-free features')
        for score in row['scores'].values():
            require((score['active'] and score['si_sdr_db'] is not None and np.isfinite(score['si_sdr_db'])) or
                    (not score['active'] and score['si_sdr_db'] is None), 'Invalid metric/activity cell')
    require(observed == expected, 'Incomplete development observations')
    return rows


def select_and_power(rows, manifest, config):
    """No test rows. All endpoint/seed curves; no clipping N_power to 500."""
    require(all(r['split'] in ('train', 'validation') for r in rows), 'Selection forbids test')
    gates, selected = {}, []
    for model in config['separators']:
        for stem in config['stems']:
            subset = [r for r in rows if r['model'] == model and r['stem'] == stem]
            delta = [dict(song_id=r['song_id'], clip_id=r['clip_id'], condition=r['condition'], seed=r['seed'],
                          delta_db=(r['scores']['always']['si_sdr_db'] - r['scores']['base']['si_sdr_db'])
                          if r['scores']['always']['active'] and r['scores']['base']['active'] else None) for r in subset]
            complete, missing = complete_song_deltas(delta, clips_for(manifest, stem, {'train', 'validation'}),
                                                     [c['id'] for c in conditions(config)], config['seeds'])
            valid = [r for r in subset if r['song_id'] in complete]
            result = select_gate([r['features'] for r in valid],
                                 [r['scores']['always']['si_sdr_db'] - r['scores']['base']['si_sdr_db'] for r in valid],
                                 [r['song_id'] for r in valid], [r['split'] for r in valid], config)
            winner = result['winner']
            diagnostics = next(c for c in result['candidates'] if c['kind'] == winner['kind'] and c['value'] == winner['value'])
            result['winner'] = portable(winner)
            result['exclusions'] = missing
            gates[f'{model}/{stem}'] = result
            selected.extend(r | {'oof_selected_always': bool(choice)} for r, choice in
                            zip(valid, diagnostics['oof_selected_always']))
    endpoints, exclusions = endpoint_deltas(selected, manifest, config, splits={'validation'}, use_oof=True)
    curves, required = {}, []
    for key, endpoint in endpoints.items():
        curves[key] = []
        for seed in config['seeds']:
            curve = power_curve(list(endpoint['song_deltas'].values()), config['power_n_grid'], seed,
                                config['power_repeats'], endpoint['null_db'])
            curves[key].extend(curve)
            passing = [r['n_songs'] for r in curve if r['wilson_lower_95'] >= config['power_target']]
            required.append(min(passing) if passing else None)
    n_power = max(required) if all(n is not None for n in required) else None
    return {'gates': gates, 'power_curves': curves, 'validation_endpoints': endpoints,
            'power_exclusions': exclusions, 'N_power': n_power,
            'power_status': 'measured' if n_power is not None else 'N_power>500; confirmation CLOSED'}


def validate_selection(root, config, context):
    require(config.get('gate_lock') is not None and type(config.get('N_power')) is int, 'Gate/N_power lock is missing')
    lock = reference(root, config['gate_lock'])
    require(lock['design_sha256'] == fingerprint(design(config)), 'Gate design mismatch')
    rows = development_rows(root, lock['development'], context['manifest'], config)
    rebuilt = select_and_power(rows, context['manifest'], config)
    require(fingerprint(rebuilt) == fingerprint(lock['selection']), 'Gate/power reconstruction differs from committed lock')
    require(rebuilt['N_power'] == config['N_power'] and config['N_power'] in config['power_n_grid'],
            'N_power must be measured across all 16 endpoints and three seeds')
    for stem in config['stems']:
        count = len(clips_for(context['manifest'], stem, {'test'}))
        require(count >= max(config['test_min_songs'], config['N_power']), 'Locked test cohort is underpowered')
    return rebuilt


def summarize_test(rows, manifest, config):
    endpoints, exclusions = endpoint_deltas(rows, manifest, config, splits={'test'})
    minimum = max(config['test_min_songs'], config['N_power'])
    sizes = {key: len(value['song_deltas']) for key, value in endpoints.items()}
    if any(n < minimum for n in sizes.values()):
        return {'status': 'BLOCKED_after_test_consumption', 'reason': 'Insufficient complete active songs',
                'song_counts': sizes, 'exclusions': exclusions, 'endpoints': endpoints, 'family': None}
    return {'status': 'analyzed', 'song_counts': sizes, 'exclusions': exclusions, 'endpoints': endpoints,
            'family': {str(seed): family_summary(endpoints, list(endpoints), config['bootstrap_repeats'], seed)
                       for seed in config['seeds']}}
