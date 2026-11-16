"""Mentor taxonomy and metrics for TRAIN-validated automatic error groups."""
from collections import Counter
import csv,hashlib,json,time
from pathlib import Path
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(pin,root=Path('/kaggle/input')):
    hits=[p for p in root.rglob(pin['filename']) if sha(p)==pin['sha256']]
    assert len(hits)==1
    return json.loads(hits[0].read_text()),hits[0]


def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only descriptive analysis'
    from w2_w4_stats import select_groups,wilson
    from w3_aggregate_stats import validate_tables,summarize
    from threadpoolctl import threadpool_limits
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('w4');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    sample={r['sample_id']:r for r in spec['sample']}
    assert len(sample)==len({r['source_id'] for r in sample.values()})==192
    tables={n:[] for n in ['per_item.jsonl','per_5s.jsonl','local_1s.jsonl']}
    for pin in spec['w3_pins']:
        result,path=read_json(dict(filename=pin['filenames']['result.json'],sha256=pin['result.json']))
        assert result['metric_binding']==spec['binding'] and result['repeats_identical']
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeat_manifest_sha256']==spec['repeats_sha256']
        for name in tables:
            p=path.parent/pin['filenames'][name];assert sha(p)==pin[name]
            tables[name].extend(json.loads(line) for line in p.read_text().splitlines())
    originals,checks=validate_tables(tables['per_item.jsonl'],tables['per_5s.jsonl'],tables['local_1s.jsonl'],spec['sample'],spec['repeats'])
    codes={};code_rows={}
    for pin in spec['w2_pins']:
        result,path=read_json(pin['result'])
        code=result['code'];assert code not in codes
        assert result['status']=='COMPLETE_W2_AGGREGATE' and result['n_sources']==192
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeats_sha256']==spec['repeats_sha256']
        assert not result['threshold_fitting'] and not result['method_selection'] and result['repeats_identical']
        prevalence,pp=read_json(pin['prevalence'])
        with Path(pin['presence_local']).open() as f:presence=list(csv.DictReader(f))
        with Path(pin['sheet_local']).open() as f:sheet=list(csv.DictReader(f))
        assert sha(pin['presence_local'])==pin['presence_sha256'] and sha(pin['sheet_local'])==pin['sheet_sha256']
        assert len(presence)==192*4*2 and len(sheet)==192
        assert {r['item_id'] for r in sheet}==set(sample) and all(r['code']==code for r in sheet)
        assert all(r['source_id']==sample[r['item_id']]['source_id'] for r in sheet)
        for item in sample:
            pair=[r for r in presence if r['item_id']==item and r['version']=='S']
            assert len(pair)==2 and pair[0]['present']==pair[1]['present']
        codes[code]=dict(train_pair=any(r['pair_validated']=='1' for r in presence),
            agreement_pass=result['agreement']['passed'],agreement=result['agreement'],
            overall=prevalence['overall']['S'],no_vocal=prevalence['vocal_class=no_vocal']['S'],
            prevalence=prevalence)
        code_rows[code]=dict(presence=presence,sheet=sheet)
    selection=select_groups(codes)
    (out/'selection.json').write_text(json.dumps(selection,indent=2,allow_nan=False)+'\n')
    cfg=SimpleNamespace(mode='W4_DESCRIPTIVE_TAXONOMY',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    groups={}
    with threadpool_limits(limits=2):
        for code in selection['selected']:
            began=time.monotonic()
            positives=[r for r in code_rows[code]['sheet'] if r['output_codes_present']=='1']
            ids=sorted(r['item_id'] for r in positives)
            counts=Counter(r['attribution'] for r in positives)
            shares={name:wilson(counts[name],len(positives)) for name in ['pre-existing','not-fixed','codec','codec×degradation','generator','NA']}
            shares['model_introduced']=wilson(sum(counts[k] for k in ['codec','codec×degradation','generator']),len(positives))
            shares['input_present']=wilson(counts['pre-existing']+counts['not-fixed'],len(positives))
            groups[code]=dict(item_ids=ids,n_sources=len(ids),attribution_counts=dict(counts),attribution_shares=shares,
                metrics=summarize(originals,ids) if len(ids)>=2 else None,
                metric_status='COMPLETE' if len(ids)>=2 else 'NA_FEWER_THAN_TWO_SOURCES',
                uncertainty='Source CI descriptive, unadjusted; automatic-label uncertainty is additional',
                interpretation='ViSQOL also defines the secondary ear; label association is not independent evidence')
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=code,official_split='test'),time.monotonic()-began,
                dict(operation='W4_group_metrics_and_attribution',n_sources=len(ids),threshold_fitting=False,method_selection=False))
            print('W4_GROUP',code,len(ids),flush=True)
    if not groups:
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='no-confirmed-groups',official_split='test'),time.monotonic()-start,
            dict(operation='W4_locked_selection',n_sources=192,groups=0,threshold_fitting=False,method_selection=False))
    (out/'codes.json').write_text(json.dumps(codes,indent=2,allow_nan=False)+'\n')
    (out/'groups.json').write_text(json.dumps(groups,indent=2,allow_nan=False)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w4/groups.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_W4_TAXONOMY',n_sources=192,n_groups=len(groups),selection=selection,
        codes_measured=sorted(codes),expected_codes=spec['expected_codes'],missing_codes=sorted(set(spec['expected_codes'])-set(codes)),
        sample_sha256=spec['sample_sha256'],repeats_sha256=spec['repeats_sha256'],repeat_values_checked=checks,
        metric_binding=spec['binding'],wall_s=time.monotonic()-start,gpu_h=0,labels='automatic',
        threshold_fitting=False,method_selection=False,official_split='test_description_only',
        evidence={p.name:sha(p) for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
