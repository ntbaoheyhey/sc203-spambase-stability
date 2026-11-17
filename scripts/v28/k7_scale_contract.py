"""K7 proxy confirmation on56 sources; all numerical execution is Kaggle-only."""
from pathlib import Path
import hashlib
import json
import math

SEED = 20261117
DRAWS = 10000
MARGINS = dict(visqol=-.02, pq=-.05, mel_ssim=-.005, kl=.05, fad=.02)


def validate_contrast(item, chosen, baseline):
    assert ((item == 'k7' and baseline == 'L10' and chosen in ['E10', 'L5', 'L15', 'N10'])
            or (item == 'k7b' and baseline == 'W_grid' and chosen == 'L_grid'))


def finite_interval(row, n=56):
    values = [row.get('mean'), *(row.get('ci95') or [])]
    return (row.get('n') == n and len(values) == 3
            and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                    and math.isfinite(v) for v in values)
            and values[1] <= values[2])


def scale_decision(target, whole, fad, runtime, *, item, chosen, baseline):
    assert Path('/kaggle/input').exists()
    validate_contrast(item, chosen, baseline)
    missing = ['blend_mean:'+m for m in ['pq', 'visqol'] if not finite_interval(target.get(m, {}))]
    missing += ['whole:'+m for m in ['pq', 'visqol', 'mel_ssim', 'kl'] if not finite_interval(whole.get(m, {}))]
    if not finite_interval(fad) or fad.get('draws') != DRAWS or fad.get('engine') != 'pinned_reference':
        missing.append('whole:fad')
    if not runtime.get('complete') or runtime.get('n_sources') != 56: missing.append('runtime')
    common = dict(item=item, chosen=chosen, baseline=baseline, target='blend_mean', raw=True,
        n_sources=56, selection8_excluded=True, natural_contiguous_90s=False,
        claim_scope='locked concatenation proxy only', margins=MARGINS,
        multiplicity='Unadjusted preregistered contrast; OR of two endpoints; no family-wise claim')
    if missing:
        return dict(common, verdict='INCONCLUSIVE', missing=missing,
                    reason='missing_or_invalid_required_evidence', all_noninferiority_pass=False)
    gains = [m for m in ['pq', 'visqol'] if target[m]['ci95'][0] > 0]
    ni = {m: (whole[m]['ci95'][1] <= MARGINS[m] if m == 'kl'
              else whole[m]['ci95'][0] >= MARGINS[m]) for m in ['pq', 'visqol', 'mel_ssim', 'kl']}
    ni['fad'] = fad['ci95'][1] <= MARGINS['fad']
    win = bool(gains) and all(ni.values())
    return dict(common, verdict='WIN' if win else 'NULL', winning_endpoints=gains,
        noninferiority=ni, all_noninferiority_pass=all(ni.values()),
        reason='target_superiority_and_all_whole_NI' if win else 'complete_evidence_did_not_meet_WIN')


def decode_embeddings(packed, digest):
    assert Path('/kaggle/input').exists()
    import base64
    import zlib
    import numpy as np
    # K7 whole embeddings are means of three CLAP vectors, stored as float64.
    # Casting these averages to float32 would change the pinned FAD input.
    assert packed['encoding'] == 'float64-le-zlib-base64-lossless'
    assert packed['shape'] == [2, 3, 56, 512]
    assert packed['alignment_order'] == ['raw', 'aligned']
    assert packed['arm_order'] == ['C', 'candidate', 'baseline']
    a = np.frombuffer(zlib.decompress(base64.b64decode(packed['payload'])), dtype='<f8').reshape(packed['shape'])
    assert np.isfinite(a).all()
    result = {label: {arm: a[i, j].tolist() for j, arm in enumerate(packed['arm_order'])}
              for i, label in enumerate(packed['alignment_order'])}
    encoded = json.dumps(result, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    assert hashlib.sha256(encoded).hexdigest() == digest
    return result


def merge_fad_shards(shards, expected):
    assert Path('/kaggle/input').exists()
    import numpy as np
    validate_contrast(expected['item'], expected['chosen'], expected['baseline'])
    ids = expected['source_ids']; selection = expected['selection_source_ids']
    assert len(ids) == len(set(ids)) == 56 and len(selection) == len(set(selection)) == 8
    assert not set(ids).intersection(selection)
    assert len(shards) == 10 and {s['part'] for s in shards} == set(range(10))
    ix = np.random.default_rng(SEED).integers(56, size=(DRAWS, 56))
    digest = hashlib.sha256(np.asarray(ix, dtype='<i8').tobytes()).hexdigest()
    keys = ['source_ids', 'selection_source_ids', 'cohort_sha256', 'evaluator_binding',
            'embeddings_sha256', 'pinned_fad_sha256', 'contract_sha256', 'fad_helper_sha256',
            'item', 'chosen', 'baseline', 'pilot_gate_sha256']
    points = shards[0]['points']
    assert set(points) == {'raw', 'aligned'} and len({s['numpy_version'] for s in shards}) == 1
    for group in points.values():
        assert set(group) == {'candidate', 'baseline'} and all(math.isfinite(v) for v in group.values())
    records = []
    for shard in sorted(shards, key=lambda s: s['part']):
        assert shard['status'] == 'COMPLETE_K7_SCALE_FAD_SHARD'
        assert shard['engine'] == 'pinned_reference' and shard['n_sources'] == 56
        assert shard['draws'] == DRAWS and shard['seed'] == SEED
        assert shard['start'] == 1000*shard['part'] and shard['stop'] == shard['start']+1000
        assert shard['indices_sha256'] == digest and shard['points'] == points
        assert all(shard[k] == expected[k] for k in keys)
        rows = shard['records']
        assert [r['draw'] for r in rows] == list(range(shard['start'], shard['stop']))
        for row in rows:
            for alignment in ['raw', 'aligned']:
                v = row[alignment]
                assert set(v) == {'candidate', 'baseline', 'delta'} and all(math.isfinite(x) for x in v.values())
                assert abs(v['delta']-(v['candidate']-v['baseline'])) <= 1e-12
        records.extend(rows)
    assert [r['draw'] for r in records] == list(range(DRAWS))
    return {a: dict(n=56, mean=points[a]['candidate']-points[a]['baseline'],
        ci95=np.quantile([r[a]['delta'] for r in records], [.025, .975]).tolist(),
        draws=DRAWS, seed=SEED, engine='pinned_reference', arm_points=points[a],
        indices_sha256=digest, unit='source', finite_sample_bias_removed=False)
        for a in ['raw', 'aligned']}
