"""Apply C2-141 to C3's independent FOCUS operating-point and guard tables."""
import csv
import io
import json
import math
from pathlib import Path


GUARDS = {'pq': 'DFT0_SONIC', 'visqol': 'S', 'kl': 'S', 'fad_clap': 'S',
          'attr.dark.abs_error_after': 'S', 'attr.xband.cosine_abs_error_after': 'S',
          'attr.comp.abs_error_after': 'S', 'attr.volume.abs_error_after': 'S'}
BLEND_GAPS = ('blend_mel_ssim', 'blend_mmsnr')
FIXED_GAPS = ('dft0_mel_ssim', 'dft0_mmsnr')
PARETO_AXES = ('target_pq', *BLEND_GAPS)


def rows_for_rule(body, rule):
    for row in csv.DictReader(io.StringIO(body)):
        if row['scope'] == rule['panel'] and row['arm'] in rule['target_arms']:
            if int(row['seed']) != rule['seed']:
                raise ValueError('The FOCUS table uses different source draws')
            yield row


def dominates(first, second):
    return (all(first[k] >= second[k] for k in PARETO_AXES)
            and any(first[k] > second[k] for k in PARETO_AXES))


def rank_key(point):
    return -point['joint_wins'], abs(point['target_pq'] - point['s_pq']), point['w']


def select_round2(points_csv, guards_csv, rule):
    targets = rule['target_arms']
    guards = {arm: {} for arm in targets}
    for row in rows_for_rule(guards_csv, rule):
        metric = row['metric']
        if GUARDS.get(metric) != row['reference']:
            continue
        if metric.startswith('attr.') and row.get('mask') != 'locked_single_' + metric.split('.')[1]:
            continue
        values = guards[row['arm']]
        if metric in values:
            raise ValueError('Repeated FOCUS guard for ' + row['arm'] + ': ' + metric)
        value = row['point_pass'] if row['status'] == 'COMPLETE' else ''
        if value not in ('True', 'False', ''):
            raise ValueError('Unexpected C3 guard decision for ' + metric)
        values[metric] = value

    points = {}
    for row in rows_for_rule(points_csv, rule):
        arm, status = row['arm'], row['status']
        if arm in points:
            raise ValueError('Repeated FOCUS operating point for ' + arm)
        point = dict(arm=arm, w=int(arm.rsplit('_w', 1)[1]) / 1000, status=status, pareto=False,
                     n_sources=int(row['n_sources']), n_pairs=int(row['n_pairs']))
        points[arm] = point
        if status == 'INCOMPLETE_FOCUS':
            continue
        if status not in ('SUPPORTED', 'OUTSIDE_MEAN_CURVE'):
            raise ValueError('Unexpected C3 operating-point status: ' + status)
        wins, supported, missing = (int(row[k]) for k in ('joint_wins', 'supported_draws', 'missing_crossings'))
        if ((point['n_sources'], point['n_pairs']) != (28, 140) or int(row['draws']) != rule['draws']
                or not 0 <= wins <= supported <= rule['draws'] or supported + missing != rule['draws']):
            raise ValueError('Expected the complete FOCUS panel and unconditional joint-win count')
        point.update(joint_wins=wins, supported_draws=supported, missing_crossings=missing)
        if status == 'OUTSIDE_MEAN_CURVE':
            continue
        point.update({k: float(row[k]) for k in (*PARETO_AXES, 's_pq', *FIXED_GAPS)})
        if not all(math.isfinite(point[k]) for k in (*PARETO_AXES, 's_pq', *FIXED_GAPS)):
            raise ValueError('Mean-curve support requires finite PQ and fidelity estimates')
        point['nonpositive_gaps'] = [k for k in (*BLEND_GAPS, *FIXED_GAPS) if point[k] <= 0]
        point['missing_guards'] = [k for k in GUARDS if not guards[arm].get(k)]
        point['failed_guards'] = [k for k in GUARDS if guards[arm].get(k) == 'False']

    if not points:
        raise ValueError('No FOCUS scores for the registered prompt-vocal candidate')
    report = dict(selected_arm=None, selected_w=None, pending_eligibility=[], points=points)
    incomplete = [a for a in targets if a not in points or points[a]['status'] == 'INCOMPLETE_FOCUS']
    if incomplete:
        return dict(report, selection_basis='INCOMPLETE_FOCUS', incomplete_arms=incomplete)
    supported = [p for p in points.values() if p['status'] == 'SUPPORTED']
    if not supported:
        return dict(report, selection_basis='NO_MEAN_SUPPORT')
    frontier = [p for p in supported if not any(dominates(other, p) for other in supported)]
    for p in frontier:
        p['pareto'] = True
    favorable = [p for p in frontier if not p['nonpositive_gaps'] and not p['failed_guards']]
    preferred = [p for p in favorable if not p['missing_guards']]
    selected = min(preferred or frontier, key=rank_key)
    # A pending point can change a preference only if it qualifies and would rank first.
    pending = [p['arm'] for p in favorable if p['missing_guards']
               and (not preferred or rank_key(p) < rank_key(selected))]
    report.update(selected_arm=selected['arm'], selected_w=selected['w'], pending_eligibility=pending,
                  selection_basis='PREFERRED' if preferred else 'DESCRIPTIVE_FALLBACK')
    return report


def main_round2_selection(spec, files):
    report = select_round2(files['operating_points.csv'], files['operating_guards.csv'], spec['rule'])
    report.update(decision=spec['rule']['decision'], scope=spec['rule']['panel'], seed=spec['rule']['seed'],
                  request_commit=spec['request_commit'],
                  checkpoint_sha256=spec['checkpoint_sha256'],
                  c3_commit=spec['c3_commit'], c3_output=spec['c3_output'], draws=spec['rule']['draws'])
    if report['selection_basis'] == 'INCOMPLETE_FOCUS':
        report.update(status='INCOMPLETE_FOCUS', n_sources=None, n_pairs=None)
    else:
        status = 'PENDING_GUARDS' if report['pending_eligibility'] else 'COMPLETE_ROUND2_SELECTION'
        report.update(status=status, n_sources=28, n_pairs=140)
    out = Path('round2-selection')
    out.mkdir(exist_ok=True)
    temp = out / 'result.json.tmp'
    temp.write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    temp.replace(out / 'result.json')
