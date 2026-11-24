"""Prospective train-only gates from stored results; never rescore audio."""
import numpy as np
from s2_lite import paired, ATTRS


def check_records(records, expected_ids):
    assert len(records) == len(expected_ids) and {r['sample_id'] for r in records} == set(expected_ids)
    assert len({r['sample_id'] for r in records}) == len(records)
    assert all(r['official_split'] == 'train' for r in records)


def gate(records, learned=False):
    rows = [r for r in records if r['fit']['fitted']]
    assert rows and all(r['official_split'] == 'train' for r in rows)
    ids = [r['source_id'] for r in rows]
    def compare(metric, branch='sonicmaster', selected=None):
        selected = rows if selected is None else selected
        return paired([r['source_id'] for r in selected],
            [r['scores']['M1'][metric] for r in selected],
            [r['scores'][branch][metric] for r in selected], metric)
    mel = compare('ssim')
    assert mel['ci_high'] is not None
    targets = []
    for attr in ATTRS:
        selected = [r for r in rows if attr in r['attributes']]
        n, sources = len(selected), len({r['source_id'] for r in selected})
        if not selected:
            targets.append(dict(attribute=attr, n=0, sources=0, status='NA', supported=False))
            continue
        denominator = max(1e-6, float(np.mean([r['scores']['input'][attr] for r in selected])))
        delta = float(np.mean([r['scores']['M1'][attr]-r['scores']['sonicmaster'][attr] for r in selected]))
        worsening = max(0., delta)/denominator
        supported = n >= 10 and sources >= 5
        targets.append(dict(attribute=attr, n=n, sources=sources, denominator=denominator,
            normalized_worsening=worsening, supported=supported,
            status=('PASS' if worsening <= .05 else 'FAIL') if supported else 'NA'))
    supported = [r for r in targets if r['supported']]
    volume_rows = [r for r in rows if 'volume' in r['attributes']]
    volume = compare('volume', 'B1-0', volume_rows) if volume_rows else None
    checks = dict(mel=('PASS' if mel['delta_method_minus_comparator'] >= .02 and mel['ci_low'] > 0 else 'FAIL'),
        targets=('PASS' if all(r['status'] == 'PASS' for r in supported) else 'FAIL') if supported else 'NA',
        volume=('PASS' if volume['delta_method_minus_comparator'] < 0 else 'FAIL') if volume else 'NA', pq='NA')
    pq = compare('pq') if learned else None
    if learned: checks['pq'] = 'PASS' if pq['delta_method_minus_comparator'] >= -.10 else 'FAIL'
    futility = mel['ci_high'] < .02
    status = 'STOP_FUTILITY' if futility else ('PASS_G2' if set(checks.values()) == {'PASS'} else 'FAIL_G2' if learned else 'LEARNED_REQUIRED')
    return dict(status=status, sources=len(set(ids)), invertible_samples=len(rows),
        total_samples=len(records), mel=mel, pq=pq, targets=targets, volume=volume,
        checks=checks, futility=futility, test_data_used=False,
        guard_scope='supported attributes on invertible dev-1 samples',
        denominator_scope='dev-1 input error, floor 1e-6')
