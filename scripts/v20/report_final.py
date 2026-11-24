"""Assemble the final report from sealed evidence and an explicit W1-W12 review."""
import argparse
import collections
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

BASE = Path('outputs/v16_20261108T162135Z')
B = BASE/'v20b'
C = BASE/'v20c'


def read(path):
    return json.loads(Path(path).read_text())


def evidence(path):
    path = Path(path)
    assert not path.is_absolute() and '..' not in path.parts
    raw = path.read_bytes()
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == raw
    return dict(path=str(path), sha256=hashlib.sha256(raw).hexdigest())


def interval(value, key='mean'):
    if value.get(key) is None:
        return 'NA'
    return f"{value[key]:+.6f} [{value['ci_low']:+.6f}, {value['ci_high']:+.6f}]"


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |',
        '| '+' | '.join(['---']*len(headers))+' |']+
        ['| '+' | '.join(map(str, row))+' |' for row in rows])


def gpu_accounting():
    rows = [json.loads(line) for line in Path('registry/v20-gpu-ledger.jsonl').read_text().splitlines()]
    assert len({r['entry_id'] for r in rows}) == len(rows)
    totals = collections.defaultdict(lambda: dict(sessions=0, logged_t4_hours=0., reserved_t4_hours=0.))
    pins = []
    for row in rows:
        if row['kind'] != 'reservation':
            continue
        account = row['account']
        name = row['entry_id'].removesuffix('-reservation')
        result_path = B/name/'gpu-accounting.json'
        result = read(result_path)
        assert result['status'] == 'TERMINAL_WITHIN_RESERVED_BOUND'
        assert result['kernel'] == row['kernel'] and not result['pending_reservation']
        assert result['charged_t4_hours'] == row['t4_hours']
        budget = read(B/name/'budget-gate.json')
        assert budget['available_hours'] >= budget['reservation_t4_hours']
        pins.extend([evidence(result_path), evidence(B/name/'budget-gate.json')])
        totals[account]['sessions'] += 1
        totals[account]['logged_t4_hours'] += result['logged_t4_hours']
        totals[account]['reserved_t4_hours'] += row['t4_hours']
        assert budget['reservation_t4_hours'] == row['t4_hours']
    return dict(accounts=dict(totals), evidence=pins, exact_billed_usage_available=False,
        logged_t4_hours=sum(r['logged_t4_hours'] for r in totals.values()),
        reserved_t4_hours=sum(r['reserved_t4_hours'] for r in totals.values()),
        cap_status='REMOVED_BY_V20C_USER_AUTHORIZATION', pending_sessions=0)


def phase_a():
    rows = []
    for kind in ('fixed', 'selected'):
        result = read(C/'s2-lite'/kind/'result.json')
        group = next(g for g in result['groups'] if g['group'] == 'All')
        assert result['samples'] == 1400 and result['metric_calls'] == 0
        for method, verdict in result['verdicts'].items():
            contrasts = {r['metric']: r for r in group['contrasts']
                if r['method'] == method and r['comparator'] == 'sonicmaster'}
            rows.append([method, result['scientific_label'], verdict['status'],
                '/'.join(verdict['criteria'][str(i)] for i in range(1, 8)),
                interval(contrasts['ssim'], 'delta_method_minus_comparator'),
                interval(contrasts['pq'], 'delta_method_minus_comparator')])
    return table(['Method', 'Label', 'Verdict', 'C1-C7', 'SSIM delta vs S [95% CI]',
                  'PQ delta vs S [95% CI]'], rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--causal', required=True)
    parser.add_argument('--codec', required=True)
    parser.add_argument('--review', required=True,
        help='Manually verified W1-W11 plus W12 self-grade; no automatic integrity claims')
    parser.add_argument('--result', required=True)
    args = parser.parse_args()
    causal = read(args.causal)
    codec = read(args.codec)
    assert causal['status'] == 'COMPLETE' and codec['status'] == 'COMPLETE_DESCRIPTIVE'
    assert causal['scientific_label'] == 'TRAIN_ONLY_EXPLORATORY_CAUSAL_ABLATION'
    assert not causal['extension_required'] and not causal['measurement_check']['requires_diagnosis']
    runs = read(B/'kaggle-runs.json')['runs']
    assert all(read(Path(r['folder'])/'latest-status.json')['status'] in
               ('COMPLETE', 'ERROR', 'CANCELLED') for r in runs), 'Active remote jobs remain'
    acceptance = read(args.review)
    assert set(acceptance['items']) == {'W'+str(i) for i in range(1, 13)}
    assert 0 <= acceptance['items']['W12']['score_out_of_10'] <= 10
    for key, item in acceptance['items'].items():
        assert item['status'] in ('PASS', 'FAIL', 'NA') and item['reason'] and item['evidence']
        for pin in item['evidence']:
            assert evidence(pin['path']) == pin
    g1 = read(B/'g1/collected/dev-results/result.json')
    calibration = read(B/'calibration50-aliasfix/collected/calibration/result.json')
    data = read(B/'data/audit.json')
    generation = read(C/'generation-completeness.json')
    assert g1['status'] == data['status'] == 'PASS'
    assert generation['status'] == 'PASS_METADATA_AUDIT'
    frozen_path = Path('FROZEN_M1_v20.json')
    g2_path = B/'g2-learned/collected/learned-dev/result.json'
    gate_result = None
    if frozen_path.exists():
        frozen = read(frozen_path)
        assert frozen['status'] == 'FROZEN_FOR_SEPARATELY_AUTHORIZED_FRESH_TEST'
        assert causal['g2_allowed'] and read(g2_path)['status'] == 'PASS_G2'
        end = 'M1_FROZEN_WAIT_G4_AUTHORIZATION'
        gate_result = read(g2_path)
        gate_pins = [evidence(frozen_path), evidence(g2_path)]
    elif causal['g2_allowed']:
        if g2_path.exists():
            gate_result = read(g2_path)
            assert gate_result['status'] in ('STOP_FUTILITY', 'FAIL_G2')
            end = gate_result['status']
            gate_pins = [evidence(g2_path)]
        else:
            from dev_analysis import gate
            cheap_path = B/'g2/collected/dev-results/result.json'
            gate_result = gate(read(cheap_path)['rows'])
            assert gate_result['futility']
            end = 'STOP_FUTILITY'
            gate_pins = [evidence(cheap_path)]
    else:
        assert not (B/'g2/submission-intent.json').exists()
        end = causal['decision_branch']
        gate_pins = []
    gpu = gpu_accounting()
    pins = [evidence(p) for p in [args.causal, args.codec, args.review,
        C/'s2-lite/result.json', C/'s2-lite/fixed/result.json', C/'s2-lite/selected/result.json',
        B/'data/audit.json', B/'data/dev.json', B/'data/fresh-test.json',
        C/'generation-completeness.json', B/'g1/collected/dev-results/result.json',
        B/'calibration50-aliasfix/collected/calibration/result.json',
        'docs/v20/AUTHORIZATION.md', 'docs/v20/NOVELTY_M1.md',
        'docs/v16/OPERATIONAL_DEVIATIONS.md']]
    result = dict(utc=datetime.now(timezone.utc).isoformat(), status=end,
        causal_branch=causal['decision_branch'], gpu=gpu, evidence=pins+gate_pins,
        g2=None if gate_result is None else {k:v for k,v in gate_result.items() if k != 'rows'},
        fresh_test_scoring_authorized=False, new_metric_calls=0,
        source_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip())
    sections = ['# SC203 v20 final evidence report',
        'Recorded stopping point: **'+end+'**. This report reads sealed results only.',
        '## Fixed B1 and exploratory C*', phase_a(),
        'All 23 groups and comparator contrasts are in REPORT_PHASE_A.md and B1_TEST_REPORT.md. '
        'Missing frozen validation normalizers remain NA; the RMS note remains applicable.',
        '## Kaggle calibration',
        table(['Metric', 'MAE', 'Maximum absolute deviation'], [[m, calibration['deviations'][m]['mae'],
            calibration['deviations'][m]['max_abs']] for m in ('ssim', 'pq', 'kl_x1000', 'lsd', 'mr_stft')]),
        f"50 samples / 150 X/V/S pairs. CLAP embedding maximum deviation: {calibration['clap_max_abs']:.9g}. "
        'Calibration is descriptive; no table mixes Mac and Kaggle branch values.',
        '## Data and M1 gates',
        f"Manifests: {data['dev_sources']} train sources (336 clips, dev-1/dev-2 24/24); "
        f"{data['fresh_test_sources']} untouched test sources (700 clips). "
        f"Generation audit: {generation['samples']} clips, no fresh-test scoring. "
        'See DATA.md for all 19 types, exclusions and hashes.',
        f"G1: {g1['invertible']} invertible fits, convergence {g1['convergence_fraction']:.3f}, "
        f"maximum {g1['max_seconds_per_clip']:.6f} s/clip. "
        f"Power estimates require {g1['power']['ssim']['required_sources']} mel-SSIM and "
        f"{g1['power']['pq']['required_sources']} PQ sources; dev-1 has 24 and is underpowered. "
        'G2/G3 stopping state: '+end+'.',
        ('G2 was not run: the causal decision requires user review.' if gate_result is None else
         'G2 Mel-SSIM delta vs S: '+interval(gate_result['mel'], 'delta_method_minus_comparator')+
         '; PQ: '+('NA (cheap-stage futility)' if gate_result['pq'] is None else
                   interval(gate_result['pq'], 'delta_method_minus_comparator'))+
         '. Checks: '+json.dumps(gate_result['checks'])+'. Full supported-attribute/volume guards are in the sealed gate result.'),
        '## Causal chain and metric validity',
        table(['Component', 'Share [95% CI]'], [[k, interval(v)] for k, v in causal['component_shares'].items()]),
        'Decision branch: **'+causal['decision_branch']+'**. Full R0-R7, H1-H4, latent and export results, '
        'codec comparisons and the chain figure are in CAUSAL_ABLATION.md. '
        'METRIC_VALIDITY.md gives all sensitivity and cross-metric results; these are not human listening scores. '
        'CODEC_CEILING.md separates descriptive official-test and train reconstruction tables.',
        '## Novelty boundary',
        'Inference-time DSP optimization, differentiable effects and prompt routing have close precedents. '
        'The candidate composition is fit f(V) to S, then apply f to X. '
        'NOVELTY_M1.md records the full-text ITO-Master/LOUDAR comparison; no priority claim is established.',
        '## GPU accounting and deviations',
        table(['Account', 'Sessions', 'Logged T4-hours', 'Retained reservation T4-hours'],
            [[a, r['sessions'], r['logged_t4_hours'], r['reserved_t4_hours']] for a, r in gpu['accounts'].items()]),
        f"Logged total {gpu['logged_t4_hours']:.6f} T4-hours; retained reservation total "
        f"{gpu['reserved_t4_hours']:.6f}. Neither is an exact bill. Caps were removed by the v20c addendum; "
        'per-job quota gates and every terminal receipt are linked in registry/v20-gpu-ledger.jsonl.',
        'Operational failures, preserved outputs and diagnosed recoveries are in OPERATIONAL_DEVIATIONS.md. '
        'The sole scientific tolerance amendment changes nine baseline FAD reproduction cells to absolute 1e-6. '
        'All seven criteria remain unchanged. PR #4 remains subject to the final private/draft/open check.',
        '## Acceptance review',
        table(['Item', 'Status', 'Reason'], [[k, v['status'], v['reason']]
            for k, v in acceptance['items'].items()]),
        f"Self-grade: {acceptance['items']['W12']['score_out_of_10']}/10. "
        'Evidence hashes are in ACCEPTANCE_v20.json and the summary result.']
    destinations = [Path(args.result), Path('docs/v20/REPORT_v20.md'), Path('ACCEPTANCE_v20.json')]
    assert all(not p.exists() for p in destinations), 'Never overwrite a final receipt'
    destinations[0].parent.mkdir(parents=True, exist_ok=True)
    destinations[0].write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    destinations[1].write_text('\n\n'.join(sections)+'\n')
    acceptance.update(review_source=evidence(args.review), final_status=end)
    destinations[2].write_text(json.dumps(acceptance, indent=2, allow_nan=False)+'\n')
    print(json.dumps(dict(status=end, output=[str(p) for p in destinations], metric_calls=0)))


if __name__ == '__main__':
    main()
