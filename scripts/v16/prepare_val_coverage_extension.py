"""Select additional variants of the same 64 val sources using metadata only."""
from common import *
from collections import Counter
from sonic_refine.data import catalog
from sonic_refine.common import DATA_REV
from audit_val_normalizer_coverage import diagnose
from b1_val_protocol import require_plan
import argparse
import traceback


def missing(rows, folds):
    # Cover the fixed label universe in every fitting partition. Counting only
    # labels currently in held-out rows can hide a useful addition: it supplies
    # one fit but introduces the same missing label into another held-out set.
    labels={a for r in rows for a in r['attributes']}
    result=set()
    for outer in folds:
        for stage,parts in [('inner',outer['inner_partitions']),('outer',[outer])]:
            for i,part in enumerate(parts):
                present={a for r in rows if r['source_id'] in part['fitting_sources'] for a in r['attributes']}
                result.update((outer['outer_fold'],stage,i,a) for a in labels-present)
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--attempt',default='v2')
    args=parser.parse_args()
    if not re.fullmatch('[a-z0-9-]+',args.attempt):raise ValueError('Unsafe attempt')
    name='val-coverage-extension-plan-'+args.attempt
    ctx=launch(name,__file__,parameters=dict(metadata_only=True,
        no_test_scores=True,no_metrics=True,same_64_sources=True,old_rows_and_source_folds_retained=True,
        selection_rule='Greedy reduction of absent fixed-universe fitting-label cells, ties by SHA256(salt+sample_id)',
        salt='v16-val-coverage-extension',new_gpu_hours=0))
    dest=OUT/name;dest.mkdir()
    try:
        return prepare(ctx,dest,name)
    except BaseException as exc:
        result=dict(utc=now(),status='FAIL',error=redact(str(exc)),traceback=redact(traceback.format_exc()),
            metric_calls=0,new_gpu_hours=0)
        put(dest/'result.json',result)
        record(ctx,name,[dest/'result.json'],status='FAIL',split='official_val_metadata_only',seed=20261108)
        raise


def prepare(ctx,dest,name):
    metadata=Path('../sonicmaster-kaggle/.qa/sonic-metadata')
    receipt=read(metadata/'receipt.json');assert receipt['revision']==DATA_REV
    for pin in receipt['files']:assert sha(metadata/pin['path'])==pin['sha256']
    catalog_rows,_=catalog(metadata)
    plan=require_plan();rows=plan['selection_rows']
    folds=read(OUT/'selection-folds-prospective/folds.json')['folds']
    sources={r['source_id'] for r in rows};old_ids={r['sample_id'] for r in rows}
    labels={a for r in rows for a in r['attributes']}
    candidates=[r for r in catalog_rows if r['official_split']=='val' and r['source_id'] in sources
        and r['id'] not in old_ids and 1<=len(r['specifics'])<=3 and set(r['specifics'])<=labels
        and r['input_sr']==r['gt_sr']==44100 and r['clip_end']-r['clip_start']==30]
    compact=lambda r:dict(sample_id=r['id'],source_id=r['source_id'],official_split='val',attributes=r['specifics'])
    added=[];trace=[];before=missing(rows,folds)
    while before:
        choices=[]
        for r in candidates:
            after=missing(rows+[compact(r)],folds)
            gain=len(before)-len(after)
            if gain>0:
                tie=hashlib.sha256((ctx['parameters']['salt']+r['id']).encode()).hexdigest()
                choices.append((-gain,tie,r,after))
        if not choices:raise RuntimeError('Existing 64-source variants cannot supply all missing fitting labels')
        _,_,choice,after=min(choices,key=lambda x:(x[0],x[1]))
        trace.append(dict(sample_id=choice['id'],label=choice['specifics'],before=len(before),after=len(after)))
        added.append(choice);rows=rows+[compact(choice)];candidates.remove(choice);before=after
    assert not any(r['missing_normalizers'] for r in diagnose(rows,folds))
    put(dest/'plan.json',dict(utc=now(),status='METADATA_PLAN_NO_INFERENCE',parameters=ctx['parameters'],
        original_plan_identity=plan['identity_sha256'],original_manifests=plan['manifests'],
        dataset_revision=DATA_REV,metadata_receipt_sha256=sha(metadata/'receipt.json'),
        added=added,selection_rows=rows,folds=folds,trace=trace,
        old_samples=64,new_samples=len(rows),sources=64,remaining_missing_normalizer_cells=0,
        future_device='MPS float32, disclosed alongside original T4 cache',
        scientific_thresholds_changed=False,metric_calls=0))
    result=dict(utc=now(),status='METADATA_COVERAGE_REPAIRED_PENDING_AUDIO',added_samples=len(added),
        samples=len(rows),sources=64,missing_normalizer_cells=0,new_gpu_hours=0,
        numeric_denominators_still_require_scoring=True,plan=artifact(dest/'plan.json'),trace=trace)
    put(dest/'result.json',result)
    record(ctx,name,[dest/'plan.json',dest/'result.json'],
        status=result['status'],split='official_val_metadata_only',seed=20261108)
    print(json.dumps(result))


if __name__=='__main__':main()
