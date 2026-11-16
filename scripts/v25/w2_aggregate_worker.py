"""Resolve independent W2 agreement and fused presence with missingness intact."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only descriptive analysis'
    from w2_w4_stats import agreement,ear_decision,fuse,prevalence,attribution
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('w2-aggregate');out.mkdir()
    for name,digest in spec['source_hashes'].items():
        assert sha(name)==digest
    sample={r['sample_id']:r for r in spec['sample']}
    repeats={r['repeat_id']:r['sample_id'] for r in spec['repeats']}
    assert len(sample)==192 and len({r['source_id'] for r in sample.values()})==192 and len(repeats)==16
    code=spec['code'];domains=spec['validation_domains']
    ears=('primary_DSP','ViSQOL_shared_headroom');arms=('X','V','Cv','S')
    records={}
    for pin in spec['pins']:
        hits=[p for p in Path('/kaggle/input').rglob('w2-score/result.json') if sha(p)==pin['result_sha256']]
        assert len(hits)==1
        root=hits[0].parent;result=json.loads(hits[0].read_text())
        assert result['status']=='COMPLETE_W2_RAW_SCORES' and result['code']==code
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeats_sha256']==spec['repeats_sha256']
        assert result['repeats_identical'] and not result['threshold_fitting'] and not result['method_selection']
        path=root/'per_ear.jsonl';assert sha(path)==pin['table_sha256']==result['per_ear_sha256']
        for line in path.read_text().splitlines():
            row=json.loads(line);item=sample[row['item_id']]
            assert row['source_id']==item['source_id'] and row['domain']==item['vocal_class']
            assert row['code']==code and row['arm'] in arms and row['ear'] in ears
            assert row['common_frames']==1320960 and row['trim_frames']==2040
            assert row['audio_sha256']==spec['audio_hashes'][row['item_id']][row['arm']]
            assert row['reference_sha256']==spec['audio_hashes'][row['item_id']]['C']
            if row['repeat_id'] is not None:
                assert repeats.get(row['repeat_id'])==row['item_id']
            validation=domains[row['domain']]
            assert row['validation_sha256']==validation['validation_sha256']
            ear=validation['ears'][row['ear']]
            adopted=code in ear['accepted_codes']
            assert row['ear_adopted']==adopted and row['pair_validated']==validation['pair_eligible']
            computed=ear_decision(row['score'],ear['calibration'][code],adopted,True)
            assert row['threshold_exceeded']==computed['threshold_exceeded'] and row['severity']==computed['severity']
            key=(row['item_id'],row['arm'],row['ear'],row['repeat_id'])
            assert key not in records,'Duplicate W2 observation'
            records[key]=row
    eligible_ids={k for k,v in sample.items() if v['vocal_class'] in domains}
    wanted={(item,arm,ear,None) for item in eligible_ids for arm in arms for ear in ears}
    wanted|={(item,arm,ear,rep) for rep,item in repeats.items() if item in eligible_ids for arm in arms for ear in ears}
    assert set(records)==wanted,'Missing or extra W2 source/arm/ear/repeat'
    checks=0
    for rep,item in repeats.items():
        if item not in eligible_ids:
            continue
        for arm in arms:
            for ear in ears:
                a=dict(records[(item,arm,ear,None)]);b=dict(records[(item,arm,ear,rep)])
                a.pop('repeat_id');b.pop('repeat_id')
                assert a==b,'Independent repeat drift'
                checks+=1
    rows=[]
    for item in sorted(eligible_ids):
        a,b=[records[(item,'S',ear,None)] for ear in ears]
        if a['pair_validated']:
            rows.append(dict(source_id=a['source_id'],arm='S',score_a=a['score'],score_b=b['score'],
                             present_a=a['threshold_exceeded'],present_b=b['threshold_exceeded']))
    agreed=agreement(rows)
    final={};output=[];sheet=[]
    for item,meta in sample.items():
        valid=item in eligible_ids
        final[item]={}
        for arm in arms:
            raw=[records.get((item,arm,ear,None)) for ear in ears]
            pair_valid=valid and raw[0]['pair_validated']
            present=fuse(raw[0]['threshold_exceeded'] if valid else None,
                         raw[1]['threshold_exceeded'] if valid else None,pair_valid,agreed['passed'])
            final[item][arm]=present
            for ear,row in zip(ears,raw):
                output.append(dict(item_id=item,source_id=meta['source_id'],version=arm,code=code,ear=ear,
                                   score=row['score'] if valid else None,present=present,
                                   severity=(row['severity'] if present else 0) if present is not None else None,
                                   threshold_exceeded=row['threshold_exceeded'] if valid else None,
                                   ear_severity=row['severity'] if valid else None,
                                   pair_validated=pair_valid,agreement_pass=agreed['passed'],eligible=valid,
                                   vocal_class=meta['vocal_class'],input_group=meta['input_group'],
                                   threshold=row['threshold'] if valid else None,
                                   validation_sha256=row['validation_sha256'] if valid else None))
        label_codes=set().union(*(set(spec['label_to_codes'].get(t,[])) for t in meta['degradation_types'].split(';')))
        sheet.append(dict(item_id=item,source_id=meta['source_id'],code=code,
                          labelled_input_degradation=meta['degradation_types'],input_codes_present=final[item]['X'],
                          output_codes_present=final[item]['S'],V_present=final[item]['V'],Cv_present=final[item]['Cv'],
                          attribution=attribution(final[item],code in label_codes),wrapper_attribution='NA',
                          wrapper_reason='S_on; no matched S_off',label_mapping_scope=spec['label_mapping_scope']))
    def csv_write(name,values):
        with (out/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(values[0]));writer.writeheader()
            writer.writerows({k:('NA' if v is None else int(v) if isinstance(v,bool) else v) for k,v in r.items()} for r in values)
    csv_write('w2_presence.csv',output);csv_write('w2_input_vs_output.csv',sheet)
    groups={'overall':list(sample)}
    for column in ['vocal_class','input_group']:
        for value in sorted({r[column] for r in sample.values()}):
            groups[column+'='+value]=[k for k,v in sample.items() if v[column]==value]
    prevalence_summary={}
    for name,ids in groups.items():
        prevalence_summary[name]={arm:prevalence([final[i][arm] for i in ids if i in eligible_ids],len(ids)) for arm in arms}
    (out/'agreement.json').write_text(json.dumps(agreed,indent=2,allow_nan=False)+'\n')
    (out/'prevalence.json').write_text(json.dumps(prevalence_summary,indent=2,allow_nan=False)+'\n')
    cfg=SimpleNamespace(mode='W2_DESCRIPTIVE_AGREEMENT',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
                        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',
                        prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=code,official_split='test'),time.monotonic()-start,
               dict(operation='W2_agreement_presence_attribution',code=code,n_sources=192,independent_repeat_checks=checks,
                    threshold_fitting=False,method_selection=False,wrapper_attribution='NA'))
    with (out/'RUN_REGISTRY.csv').open() as f:
        registry=list(csv.DictReader(f))
    for row in registry:
        row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w2-aggregate/prevalence.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    result=dict(status='COMPLETE_W2_AGGREGATE',code=code,n_sources=192,validated_domains=sorted(domains),
                n_eligible_sources=len(eligible_ids),n_repeat_checks=checks,repeats_identical=True,agreement=agreed,
                sample_sha256=spec['sample_sha256'],repeats_sha256=spec['repeats_sha256'],
                threshold_fitting=False,method_selection=False,wall_s=time.monotonic()-start,gpu_h=0,
                evidence={p.name:sha(p) for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
