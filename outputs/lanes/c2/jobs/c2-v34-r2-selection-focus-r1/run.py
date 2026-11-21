import base64,json,zlib
FILES=json.loads(zlib.decompress(base64.b64decode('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')))
SPEC=json.loads('{"code_commit": "cc24a713a8612bad903b21bf629f257d2c5f48f7", "c3_commit": "2c3ad082ea8d3a8c28e7e04d56604cad3c6553c4", "c3_output": "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1", "rule": {"decision": "C2-141", "panel": "FOCUS_union", "target_arms": ["IAD_PLABELS_VSTEM_SONIC_w0250", "IAD_PLABELS_VSTEM_SONIC_w0500", "IAD_PLABELS_VSTEM_SONIC_w0750", "IAD_PLABELS_VSTEM_SONIC_w1000"], "frozen_reference": "IAD_SONIC_w0250", "frozen_reference_checkpoint_sha256": "6794d3ffc3a7765340c016d1f430ad41f3dbba1ca36f8f125d6003c90b439563", "fixed_control": "DFT0_SONIC", "fixed_control_w": 1, "guard_plan": {"path": "docs/v33/G1_RULE.md", "commit": "97e0f0f5fa4bf9607c1dc6bce6d465d942d2f4d2"}, "matched_control": "Blend X/S on the frozen 16-node grid at the target Audiobox PQ", "fidelity": ["Mel-SSIM", "Multi-Mel-SNR"], "draws": 10000, "seed": 20261120, "joint_wins": "On each shared source draw, count one win only if each fidelity exceeds both DFT0 and the best blend for that fidelity over all PQ crossings. A missing crossing counts as zero wins and stays in the denominator.", "report": "For each eligible strength return the mean target and S PQ, all mean-curve roots, paired fidelity gaps, supported and missing draw counts, joint wins out of 10000, conditional intervals, and the guard estimates for development selection. Compare PQ to DFT0 and ViSQOL, paired-variant FAD-CLAP and raw KL to S. Measure each FOCUS attribute against S on its locked single-degradation subset."}, "request_commit": "20a0783e9ca27de8b9af0ef89b47610d0acd067f", "checkpoint_sha256": "5868c197dcaa03fd22cc468c1d989237ba7086f64ec90c07e157123270b701db", "kernel_ref": "vientaifjs/sc203-c2-v34-r2-selection-focus-r1", "embedded_hashes": {"operating_points.csv": "5273f17d174004182979bcb100fd476b34d94bd252b772fa9421d361e7266371", "operating_guards.csv": "91e8e73c86acb8fa47ecdb713bf788bec2cce5ccd723dbd36f14cbb6b5b98d83"}}')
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

main_round2_selection(SPEC,FILES)
