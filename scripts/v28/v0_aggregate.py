"""Kaggle-only V0 source intervals, cohort FAD and locked screening verdict."""
import hashlib
import json
from pathlib import Path
import time
from v0_contract import ARMS, BRANCHES, SPACES, PRIMARY, N
from v0_contract import index_rows, paired_delta, source_interval, diagnostic_gate


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n')


def main(spec):
    assert Path('/kaggle/input').exists(), 'Statistics execute only on Kaggle'
    import numpy as np
    from pinned_fad import frechet_distance
    from threadpoolctl import threadpool_limits
    threadpool_limits(limits=2)
    started = time.perf_counter()
    out = Path('v0-aggregate'); out.mkdir(exist_ok=False)
    ids = spec['cohort']['phase_source_ids']['diagnostic']
    assert len(ids) == len(set(ids)) == 8
    seen = set(); records = []; embeddings = {}; bindings = set(); missing = []
    for pin in spec['parts']:
        hits = [p for p in Path('/kaggle/input').rglob('v0-score/result.json') if sha(p) == pin['sha256']]
        assert len(hits) == 1
        base = hits[0].parent; result = json.loads(hits[0].read_text())
        assert result['status'] == 'COMPLETE_V0_SCORE_PART'
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['inference_sha256'] == spec['inference_sha256']
        assert result['support_frames'] == N and result['source_hashes'] == spec['score_source_hashes']
        assert result['n_sources'] == len(result['source_ids']) and not seen.intersection(result['source_ids'])
        seen.update(result['source_ids']); bindings.add(result['evaluator_binding'])
        for f in result['files']: assert sha(base / f['path']) == f['sha256']
        records.extend(json.loads(line) for line in (base/'scores.jsonl').read_text().splitlines())
        missing.extend(result['missing'])
        for line in (base/'embeddings.jsonl').read_text().splitlines():
            row = json.loads(line)
            key = tuple(row[k] for k in ('source_id', 'branch', 'space', 'aligned', 'arm'))
            assert key not in embeddings
            embeddings[key] = row['embedding']
    assert seen == set(ids) and len(bindings) == 1
    indexed = index_rows(records)
    regions = ('whole', '0_10', '10_20', '20_end')
    expected = {(sid, b, s, aligned, region, a) for sid in ids for b in BRANCHES
                for s in SPACES for aligned in (False, True) for region in regions for a in ARMS}
    assert set(indexed) <= expected, 'No unregistered experimental cells'
    absent = sorted(expected-set(indexed))
    complete = not missing and not absent
    for row in records:
        if any(row.get(m) is None or not np.isfinite(row[m]) for m in PRIMARY): complete = False
    contrasts = [(a, 'codec_only') for a in ARMS if a != 'codec_only'] + [
        ('split_native', 'codec_after_resum'), ('separation_only', 'identity'), ('split_residual', 'split_native')]
    metrics = ('pq', 'visqol', 'mel_ssim', 'kl', 'mse', 'si_sdr_local', 'lsd_local',
               'stereo_abs_error', 'rms', 'peak', 'overrange_fraction')
    summaries = []
    means = {b: {s: {} for s in SPACES} for b in BRANCHES}
    for b in BRANCHES:
        for s in SPACES:
            for aligned in (False, True):
                for region in regions:
                    for arm, baseline in contrasts:
                        for metric in metrics:
                            if s == 'vocal' and metric == 'stereo_abs_error': continue
                            delta = paired_delta(indexed, ids, b, s, aligned, region, arm, metric, baseline)
                            summary = source_interval(delta, ids) if delta is not None else dict(
                                mean=None, ci95=None, n_sources=0, unit='source', reason='Incomplete full-cohort paired metric')
                            summaries.append(dict(branch=b, space=s, aligned=aligned, region=region,
                                contrast=arm+'-'+baseline, metric=metric, **summary))
                            if not aligned and region == 'whole' and arm == 'split_residual' and baseline == 'codec_only' and metric in PRIMARY:
                                means[b][s][metric] = summary['mean']
    decision = diagnostic_gate(means, complete=complete)
    dump(out/'decision.json', decision)
    with (out/'source-contrasts.jsonl').open('w') as stream:
        for row in summaries: stream.write(json.dumps(row, allow_nan=False)+'\n')
    fad = []
    for s in SPACES:
        for aligned in (False, True):
            ref_keys = [(sid, 'reference', s, aligned, 'reference') for sid in ids]
            if any(k not in embeddings for k in ref_keys): continue
            reference = np.asarray([embeddings[k] for k in ref_keys], dtype=np.float64)
            for b in BRANCHES:
                points = {}
                for arm in ARMS:
                    keys = [(sid, b, s, aligned, arm) for sid in ids]
                    if any(k not in embeddings for k in keys): continue
                    candidate = np.asarray([embeddings[k] for k in keys], dtype=np.float64)
                    points[arm] = float(frechet_distance(candidate, reference))
                    fad.append(dict(branch=b, space=s, aligned=aligned, arm=arm, fad=points[arm],
                        n_sources=len(ids), ci95=None, scope='cohort point; no diagnostic FAD CI'))
                for arm, baseline in contrasts:
                    if arm in points and baseline in points:
                        fad.append(dict(branch=b, space=s, aligned=aligned, contrast=arm+'-'+baseline,
                            delta_fad=points[arm]-points[baseline], n_sources=len(ids), ci95=None))
    dump(out/'fad-points.json', fad)
    dump(out/'completeness.json', dict(complete=complete, missing=missing, absent_cells=absent,
        observed_cells=len(indexed), expected_cells=len(expected), source_ids=ids))
    # Preserve inference diagnostics/runtime verbatim; never recompute them on the Mac.
    hits = [p for p in Path('/kaggle/input').rglob(spec['inference_result_path']) if sha(p) == spec['inference_sha256']]
    assert len(hits) == 1
    inference = json.loads(hits[0].read_text())
    dump(out/'inference-record.json', inference)
    pins = [dict(path=p.name, sha256=sha(p), bytes=p.stat().st_size) for p in sorted(out.iterdir()) if p.is_file()]
    result = dict(status='COMPLETE_V0_DIAGNOSTIC_AGGREGATE', decision=decision,
        next_action=decision['next_action'], is_win=False, source_ids=ids, n_sources=len(ids),
        cohort_sha256=spec['cohort_sha256'], inference_sha256=spec['inference_sha256'],
        evaluator_binding=next(iter(bindings)), bootstrap=dict(unit='source', paired=True, draws=10000, seed=20261117),
        complete_primary=complete, files=pins, wall_s=time.perf_counter()-started, gpu_h=0,
        official_split='train', fresh_test_accessed=False,
        interpretation='Frozen separator/codec/EQ-Reverb route; vocal reference is a pseudo-reference; no robotic label validated')
    dump(out/'result.json', result)
