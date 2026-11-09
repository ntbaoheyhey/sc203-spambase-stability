"""Metadata proof of missing cross-fit denominators, without scores or trials."""
from common import *
from b1_val_protocol import require_plan


def diagnose(rows, folds):
    result=[]
    for outer in folds:
        for label,parts in [('inner',outer['inner_partitions']),('outer',[outer])]:
            for i,part in enumerate(parts):
                fitting={a for r in rows if r['source_id'] in part['fitting_sources'] for a in r['attributes']}
                missing=[dict(sample_id=r['sample_id'],source_id=r['source_id'],
                    attributes=[a for a in r['attributes'] if a not in fitting]) for r in rows
                    if r['source_id'] in part['held_out_sources'] and any(a not in fitting for a in r['attributes'])]
                result.append(dict(outer_fold=outer['outer_fold'],stage=label,partition=i,
                    missing_normalizers=missing))
    return result


def main():
    ctx=launch('val-normalizer-coverage',__file__,parameters=dict(metadata_only=True,real_trials=0,
        waveform_reads=0,metric_calls=0,selection_performed=False))
    dest=OUT/'val-normalizer-coverage';dest.mkdir()
    plan=require_plan();folds=read(OUT/'selection-folds-prospective/folds.json')['folds']
    put(dest/'intent.json',dict(utc=now(),plan_identity=plan['identity_sha256'],
        manifests=plan['manifests'],implementation=artifact(__file__),
        guard_implementation=artifact('scripts/v16/b1_selection_cv.py'),parameters=ctx['parameters']))
    records=diagnose(plan['selection_rows'],folds)
    blocked=sorted({r['outer_fold'] for r in records if r['stage']=='inner' and r['missing_normalizers']})
    final_missing=sorted({a for r in records if r['stage']=='outer' for m in r['missing_normalizers'] for a in m['attributes']})
    put(dest/'partitions.json',records)
    result=dict(utc=now(),status='STRUCTURALLY_UNRESOLVED_CV',inner_blocked_folds=blocked,
        final_missing_labels=final_missing,all_150_slots_would_fail_guard_support=len(blocked)==5,
        samples=64,sources=64,real_trials=0,metric_calls=0,waveform_reads=0,new_gpu_hours=0,
        scientific_loss_claim=False,existing_folds_unchanged=True,
        explanation='With the committed guard, missing fitting-only denominators stay unresolved even for an identity prediction. No audio/score can restore absent fitting label support.')
    put(dest/'result.json',result)
    record(ctx,'v16_val_normalizer_coverage',[dest/'intent.json',dest/'partitions.json',dest/'result.json'],
        status=result['status'],split='official_val_metadata_only',seed=20261108)
    print(json.dumps(result))


if __name__=='__main__':main()
