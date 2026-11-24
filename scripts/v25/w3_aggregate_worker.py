"""Full panel aggregation from pinned CPU score shards, on Kaggle only."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    from threadpoolctl import threadpool_limits
    from w3_aggregate_stats import ARMS,validate_tables,summarize,scalar_summary,flatten
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('w3-aggregate');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    tables={name:[] for name in ['per_item.jsonl','per_5s.jsonl','local_1s.jsonl']}
    for pin in spec['pins']:
        hits=[p for p in Path('/kaggle/input').rglob(pin.get('filenames',{}).get('result.json','w3-score/result.json')) if sha(p)==pin['result.json']]
        assert len(hits)==1
        result=json.loads(hits[0].read_text());root=hits[0].parent
        assert result['status']=='COMPLETE_W3_PART' and result['metric_binding']==spec['binding']
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeat_manifest_sha256']==spec['repeats_sha256']
        assert result['repeats_identical']
        for name in tables:
            path=root/pin.get('filenames',{}).get(name,name);assert sha(path)==pin[name]
            tables[name].extend(json.loads(line) for line in path.read_text().splitlines())
    assert len(spec['sample'])==192 and len(spec['repeats'])==16 and len(spec['pins'])==8
    originals,n_checks=validate_tables(tables['per_item.jsonl'],tables['per_5s.jsonl'],tables['local_1s.jsonl'],spec['sample'],spec['repeats'])
    repeat_proof=dict(n_repeat_sources=16,n_arm_repeats=80,n_values_compared=n_checks,all_identical=True,
        reused_metric_cache=False,repeats_excluded_from_summary=True)
    (out/'repeat_verification.json').write_text(json.dumps(repeat_proof,indent=2)+'\n')
    sample=spec['sample'];groups={'overall':[r['sample_id'] for r in sample]}
    for column in ['vocal_class','input_group']:
        for value in sorted({r[column] for r in sample}):
            groups[column+'='+value]=[r['sample_id'] for r in sample if r[column]==value]
    summaries={};segments={}
    cfg=SimpleNamespace(mode='W3_DESCRIPTIVE_AGGREGATE',persistent=False,two_gpu=False,
        vae_fp16=False,amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,
        seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    with threadpool_limits(limits=2):
        for group,ids in groups.items():
            tick=time.monotonic();summaries[group]=summarize(originals,ids)
            segments[group]={}
            for left in range(0,30,5):
                indexed={(r['item_id'],r['arm']):r for r in tables['per_5s.jsonl']
                    if r['repeat_id'] is None and r['start_s']==left and r['item_id'] in ids}
                rows=[{a:flatten(indexed[(sid,a)],segment=True) for a in ARMS} for sid in ids]
                segments[group][str(left)]=scalar_summary(rows)
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=group,official_split='test'),time.monotonic()-tick,
                dict(operation='W3_descriptive_panel_aggregation',n_sources=len(ids),scalar_draws=10000,
                    fad_draws=2000,no_method_selection=True,threshold_fitting=False,binding=spec['binding']))
            (out/'checkpoint.json').write_text(json.dumps(dict(groups_complete=list(summaries),wall_s=time.monotonic()-start))+'\n')
            print('W3_AGGREGATED',group,len(ids),flush=True)
    (out/'whole_summary.json').write_text(json.dumps(summaries,indent=2,allow_nan=False)+'\n')
    (out/'segment_summary.json').write_text(json.dumps(segments,indent=2,allow_nan=False)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w3-aggregate/whole_summary.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    result=dict(status='COMPLETE_W3_AGGREGATE',n_sources=len(originals),repeat_verification=repeat_proof,
        group_sizes={k:len(v) for k,v in groups.items()},wall_s=time.monotonic()-start,gpu_h=0,
        binding=spec['binding'],sample_sha256=spec['sample_sha256'],repeats_sha256=spec['repeats_sha256'],
        labels_produced=0,threshold_fitting=False,method_selection=False,official_split='test_description_only',
        evidence={p.name:sha(p) for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
