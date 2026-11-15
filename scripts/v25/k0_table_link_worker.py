"""Summarize existing scorer tables on Kaggle; no new audio scoring."""
import hashlib
import json
from pathlib import Path
import statistics
import time


def main(spec):
    assert Path('/kaggle/input').exists()
    begin = time.perf_counter()
    out = Path('table-link'); out.mkdir()
    targets = {'ssim': .609, 'kl_x1000': .893, 'PQ': 7.705, 'clip': .153}
    candidates = []; unions = {}; conflicts = []
    for table in spec['tables']:
        grouped = {}
        for row in table['rows']:
            for metric, value in row['values'].items():
                if metric not in targets: continue
                grouped.setdefault(metric, []).append(value)
                key = (row['sample_id'], metric)
                if key in unions and abs(unions[key]['value'] - value) > 1e-10:
                    conflicts.append(dict(sample_id=key[0], metric=metric,
                        previous=unions[key], other=dict(ref=table['ref'], value=value)))
                else:
                    unions[key] = dict(value=value, ref=table['ref'])
        candidates.append(dict(ref=table['ref'], source_sha256=table['source_sha256'],
            n_rows=len(table['rows']), means={k:statistics.fmean(v) for k,v in grouped.items()}))
    pooled = {}
    for metric, target in targets.items():
        vals = [r['value'] for (item,k),r in unions.items() if k == metric]
        pooled[metric] = dict(n_items=len(vals), mean=statistics.fmean(vals) if vals else None,
            table1_target=target, rounds_to_table1=(round(statistics.fmean(vals),3)==target) if vals else False)
    result = dict(status='COMPLETE_K0_TABLE_LINK_AUDIT', candidates=candidates, pooled=pooled,
        conflicting_duplicate_values=conflicts, n_scorer_kernels=spec['n_scorers'],
        table1_link='UNRESOLVED', reasons=[
            'Scorer tables cover production shards, not the complete 7000-item report population.',
            'No report identifier or aggregate artifact binds these scorer versions to Table 1.',
            'FAD is set-level: embeddings or an existing aggregate are needed; shard FAD must not be averaged.',
            'Rounded coincidences alone do not establish provenance.'],
        inference_calls=0, metric_calls=0, wall_s=time.perf_counter()-begin, gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],pooled=pooled,conflicts=len(conflicts))),flush=True)
