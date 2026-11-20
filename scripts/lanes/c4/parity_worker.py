"""Re-score one fixed H1 TRAIN source and compare against private mounted rows."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def find_pin(relative,digest):
    hits=[p for p in (Path('/')/'kaggle/input').rglob(relative) if p.is_file() and sha(p)==digest]
    assert len(hits)==1, 'Pinned TRAIN reference is not uniquely mounted'
    return hits[0]


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line]


def main(spec):
    start=time.monotonic()
    assert (Path('/')/'kaggle/input').is_dir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    from src.lanes.c4.eval.c1_runtime import run
    from src.lanes.c4.eval.parity import compare_rows
    binding=json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text())
    reference=spec['parity_reference']
    path=find_pin(reference['result_path'],reference['result_sha256'])
    original=json.loads(path.read_text())
    assert original['status']=='COMPLETE_H1_SCORE' and original['official_split']=='train'
    sid=reference['source_id']
    assert sid in original['source_ids'] and len(spec['entries'])==1
    worker=dict(spec,source_hashes=binding['files_sha256'])
    run(worker,binding)
    out=Path(spec['output_root'])
    score_result=json.loads((out/'result.json').read_text())
    comparisons={}
    for arm in spec['arms']:
        rel='rows/'+sid+'-'+arm+'.jsonl'
        pin=next(p for p in original['files'] if p['path']==rel)
        old=path.parent/rel;assert sha(old)==pin['sha256']
        comparisons[arm]=compare_rows(rows(old),rows(out/rel))
    old_align=next(r for r in rows(path.parent/'alignment.jsonl') if r['source_id']==sid)
    pin=next(p for p in original['files'] if p['path']=='alignment.jsonl')
    assert sha(path.parent/'alignment.jsonl')==pin['sha256']
    new_align=rows(out/'alignment.jsonl')[0]
    exact_alignment=all(old_align[k]==new_align[k] for k in ['aligned_common_limits','base_trim_frames','support_id','audio'])
    exact_lags=all(old_align['global_lags'][arm][method]['lag_samples']==new_align['global_lags'][arm][method]['lag_samples']
                   for arm in spec['arms'] for method in ['xcorr','gcc_phat'])
    runtime_binding_matches=score_result['evaluator_binding']==original['evaluator_binding']
    passed=all(r['all_pass'] for r in comparisons.values()) and exact_alignment and exact_lags and runtime_binding_matches
    # Keep the original scorer result as evidence, then make a dedicated parity receipt.
    (out/'scorer-result.json').write_text(json.dumps(score_result,indent=2)+'\n')
    receipt=dict(status='COMPLETE_C4_TRAIN_PARITY' if passed else 'FAIL_C4_TRAIN_PARITY',
        all_pass=passed,source_id=sid,official_split='train',comparisons=comparisons,
        exact_alignment=exact_alignment,exact_lags=exact_lags,runtime_binding_matches=runtime_binding_matches,
        reference_result_sha256=reference['result_sha256'],reference_kernel=reference['source_kernel'],
        source_bundle_sha256=sha('src/lanes/c4/eval/c1_sources.json'),
        source_hashes=spec['source_hashes'],evaluator_binding=score_result['evaluator_binding'],
        wall_s=time.monotonic()-start,gpu_h=0,new_inference_calls=0,
        fad_status='NOT_VALIDATED_DISTRIBUTION_PARITY_REQUIRES_FULL_COHORT',
        metric_extensions='NOT_VALIDATED',scientific_margin_gate='PENDING_C2_PREREG')
    (out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n')
    assert passed, 'TRAIN parity failed; inspect receipt before any harness admission'
