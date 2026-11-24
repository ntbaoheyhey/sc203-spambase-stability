"""Summarize immutable baseline-only PQ diagnostic receipts; no new scoring."""
from common import *
import numpy as np


def summarize(rows, key, seed=20261108):
    sources = sorted({r['source_id'] for r in rows})
    totals = np.array([sum(key(r) for r in rows if r['source_id'] == sid) for sid in sources])
    counts = np.array([sum(r['source_id'] == sid for r in rows) for sid in sources])
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(sources), (1000, len(sources)))
    means = totals[draws].sum(1)/counts[draws].sum(1)
    values = np.array([key(r) for r in rows])
    return dict(pairs=len(rows), sources=len(sources), mean=float(values.mean()),
        ci95=np.quantile(means, [.025, .975]).tolist(),
        max_absolute=float(abs(values).max()), minimum=float(values.min()), maximum=float(values.max()))


def main():
    ctx = launch('pq-audit-summary', __file__, parameters=dict(seed=20261108,
        bootstrap_resamples=1000, cluster='source_id', no_new_scores=True))
    dest = OUT/'pq-audit-summary'; dest.mkdir()
    audit = OUT/'pq-baseline-audit-v2'
    paths = sorted(audit.glob('*_deg*-*.json'))
    rows = [read(p) for p in paths]
    result = read(audit/'result.json')
    assert len(rows) == result['pairs'] == 150
    assert len({(r['sample_id'], r['branch']) for r in rows}) == 150
    assert len({r['sample_id'] for r in rows}) == 50
    registry = [json.loads(s) for s in REGISTRY.read_text().splitlines()]
    entry = next(r for r in registry if r['run_id'] == 'v16_pq_baseline_audit_v2')
    for pin in entry['artifacts']:
        assert sha(pin['path']) == pin['sha256'], 'Immutable PQ audit pin mismatch'
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'],
        inputs=[artifact(audit/'result.json'), *[artifact(p) for p in paths]],
        scope='Original fixed baseline scores only; no configuration selection or new branch'))
    groups = {}
    for branch in ['All', 'input', 'vae', 'sonicmaster']:
        selected = rows if branch == 'All' else [r for r in rows if r['branch'] == branch]
        groups[branch] = dict(
            direct_minus_historical=summarize(selected, lambda r: r['preprocessing_delta']['PQ']),
            direct_minus_teammate=summarize(selected, lambda r: r['direct']['PQ']-r['external_parity']['PQ']['expected']),
            failed_external_PQ_checks=sum(not r['external_parity']['PQ']['passed'] for r in selected))
    summary = dict(utc=now(), status='DIAGNOSTIC_COMPLETE_EXTERNAL_PARITY_FAIL', groups=groups,
        no_new_method_scored=True, baseline_table_replaced=False, original_gates_unchanged=True,
        interval_scope='Descriptive source-cluster bootstrap on fixed 50-sample audit subset; no simultaneous coverage')
    put(dest/'result.json', summary)
    lines = ['# PQ preprocessing and external parity audit', '',
        'This is a fixed-baseline diagnostic on the 50 IDs already locked for evaluator parity. '
        'No B1 waveform, validation trial or selected configuration was produced. Original run1400 '
        'and R2-alt tables remain unchanged. The original parity gate remains FAIL.', '',
        'The released Audiobox predictor averages stereo channels, then resamples directly from '
        '44.1 kHz to 16 kHz. The historical Mac wrapper first uses librosa/soxr_hq to resample '
        '44.1 kHz to 48 kHz, then passes that mono signal to the same predictor for 48 kHz to '
        '16 kHz. This experiment holds the verified checkpoint, CPU runtime, waveform bytes '
        'and original branch lengths constant and changes only this preprocessing path. '
        'It does not use the common-prefix crop or any alignment/level adjustment.', '',
        '| Branch | Pairs / sources | PQ direct minus historical | Descriptive 95% source CI | Max absolute change |',
        '|---|---:|---:|---|---:|']
    for branch, group in groups.items():
        r = group['direct_minus_historical']
        lines.append(f"| {branch} | {r['pairs']} / {r['sources']} | {r['mean']:+.9f} | "
                     f"[{r['ci95'][0]:+.9f}, {r['ci95'][1]:+.9f}] | {r['max_absolute']:.9f} |")
    lines += ['', 'The maximum individual PQ change is 0.000264168. On this audited subset, '
        'the resampling detour has a small numerical effect relative to the locked 0.10 PQ allowance. '
        'That does not establish equivalence on all audio or explain the whole cross-device pipeline gap. '
        'The table pools the original audit subset, not a representative estimate of all run1400 variants.', '',
        'Direct released inference still fails 4/150 PQ comparisons at the original 1e-6 relative '
        'tolerance; the maximum external absolute PQ difference is 0.000008583. Across all four '
        'Audiobox axes, 21/600 checks fail. This CPU comparison does not isolate CPU versus GPU '
        'arithmetic as the cause. Two first-ID controls (input and SonicMaster) are bitwise repeatable '
        'at the returned score level, and tensor-input scores exactly match file-API scores. '
        'These controls validate those two execution paths only; they cannot turn external failures into PASS.', '',
        'The model loaded its full verified state dict strictly, in float32 without autocast. '
        'Checkpoint, wheel, model configuration and package versions are pinned in model-coverage.json. '
        'The initial audit failed before scoring because rich was missing; that FAIL receipt remains. '
        'The v2 audit followed a dependency repair and used the unchanged 50 IDs.', '',
        'Any future permitted comparison should explicitly pin the direct released preprocessing '
        'recipe. No existing score is silently replaced. This recommendation concerns implementation '
        'fidelity to the released API, not a method choice or relaxation of the pending gates.', '',
        'Evidence: `outputs/v16_20261108T162135Z/pq-baseline-audit-v2/` and '
        '`outputs/v16_20261108T162135Z/pq-audit-summary/{intent,result}.json`. '
        'Intervals use 1,000 source-cluster resamples with seed20261108.']
    doc = DOCS/'PQ_PREPROCESSING_AUDIT.md'
    with doc.open('x') as stream: stream.write('\n'.join(lines)+'\n')
    record(ctx, 'v16_pq_audit_summary', [dest/'intent.json', dest/'result.json', doc],
        status=summary['status'], split='fixed_official_test_baseline_diagnostic', seed=20261108)
    print(json.dumps(summary))


if __name__ == '__main__': main()
