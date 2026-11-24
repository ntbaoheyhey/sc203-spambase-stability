"""Kaggle-only descriptive counts from already-scored, hash-pinned W3 tables."""
import csv
import hashlib
import json
import time
from pathlib import Path
from types import SimpleNamespace


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    for name,value in spec['source_hashes'].items():assert sha(name)==value
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('w3-description');out.mkdir()
    table=[]
    for pin in spec['pins']:
        hits=[p for p in Path('/kaggle/input').rglob(pin.get('filenames',{}).get('result.json','w3-score/result.json')) if sha(p)==pin['result.json']]
        assert len(hits)==1
        result=json.loads(hits[0].read_text())
        assert result['status']=='COMPLETE_W3_PART' and result['metric_binding']==spec['binding']
        assert result['sample_sha256']==spec['sample_sha256'] and result['repeat_manifest_sha256']==spec['repeats_sha256']
        path=hits[0].parent/pin.get('filenames',{}).get('per_item.jsonl','per_item.jsonl')
        assert sha(path)==pin['per_item.jsonl']
        table.extend(json.loads(line) for line in path.read_text().splitlines())
    sample={r['sample_id']:r for r in spec['sample']};assert len(sample)==192
    indexed={}
    for row in table:
        if row['repeat_id'] is not None:continue
        key=(row['item_id'],row['arm']);assert key not in indexed
        assert row['source_id']==sample[row['item_id']]['source_id']
        indexed[key]=row['values']
    assert set(indexed)=={(sid,a) for sid in sample for a in ['C','X','V','Cv','S']}
    stereo=[sid for sid,r in sample.items() if r['input_group']=='Stereo-single'];assert len(stereo)==32
    groups={'all':stereo}
    groups.update({domain:[sid for sid in stereo if sample[sid]['vocal_class']==domain] for domain in ['vocal','no_vocal']})
    counts={}
    for name,ids in groups.items():
        rows=[]
        for sid in ids:
            s,v=indexed[sid,'S'],indexed[sid,'V']
            rows.append(dict(source_id=sample[sid]['source_id'],sample_id=sid,vocal_class=sample[sid]['vocal_class'],
                stereo_error_reduced=s['attributes']['stereo']<v['attributes']['stereo'],
                mel_ssim_lower=s['mel_ssim']<v['mel_ssim'],kl_higher=s['kl_x1000']>v['kl_x1000'],
                visqol_lower=s['visqol']['value']<v['visqol']['value']))
        counts[name]=dict(n_sources=len(ids),**{k:sum(r[k] for r in rows) for k in ['stereo_error_reduced','mel_ssim_lower','kl_higher','visqol_lower']})
        if name=='all':(out/'per_source.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
    result=dict(status='COMPLETE_W3_DESCRIPTION_AUDIT',stereo_counts=counts,n_panel_sources=192,
        sample_sha256=spec['sample_sha256'],binding=spec['binding'],official_split='test_description_only',
        labels_produced=0,method_selection=False,threshold_fitting=False,metric_recomputation=False,
        audio_calls=0,model_calls=0,wall_s=time.monotonic()-start,gpu_h=0)
    cfg=SimpleNamespace(mode='W3_DESCRIPTIVE_COUNTS',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=0,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='stereo-fixed-panel',official_split='test'),result['wall_s'],
        dict(operation='W3_descriptive_counts_existing_tables',no_method_selection=True,threshold_fitting=False,metric_calls=0))
    with (out/'RUN_REGISTRY.csv').open() as f:ledger=list(csv.DictReader(f))
    for row in ledger:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w3-description/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(ledger)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
