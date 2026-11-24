"""Diagnose saved TRAIN waveforms without loading or rerunning a separator."""
import hashlib
import json
from pathlib import Path
import time


def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def mount(pattern,digest):
    hits=[p for p in Path('/kaggle/input').rglob(pattern) if sha(p)==digest]
    assert len(hits)==1,(pattern,len(hits))
    return hits[0]


def main(spec):
    assert Path('/kaggle/input').exists(),'Numerical diagnosis is Kaggle-only'
    import numpy as np
    import soundfile as sf
    import importlib.metadata as md
    start=time.perf_counter()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    sp=mount('v29-train-stage/result.json',spec['stage_sha256'])
    stage=json.loads(sp.read_text())
    item=next(r for r in stage['rows'] if r['source_id']=='1592523')
    assert item['official_split']=='train'
    n=1320960
    def read(root,pin):
        p=root/pin['path'];assert sha(p)==pin['sha256']
        x,sr=sf.read(p,dtype='float32',always_2d=True)
        assert sr==44100 and x.shape[1]==2 and x.shape[0]>=n and np.isfinite(x).all()
        return x[:n].astype(np.float64)
    mixes={k:read(sp.parent,{'path':item[k+'_file'],'sha256':item[k+'_sha256']}) for k in ['C','X']}
    def stats(x,mix):
        energy=float(np.mean(x*x));me=float(np.mean(mix*mix))
        return dict(peak=float(np.max(np.abs(x))),count_abs_ge_0_999=int(np.count_nonzero(np.abs(x)>=.999)),
            sample_count=int(x.size),mean=float(np.mean(x)),channel_mean=np.mean(x,axis=0).tolist(),
            energy=energy,energy_ratio_to_mixture=energy/me if me>0 else None)
    records=[]
    for pin in spec['screens']:
        p=mount('v29-train-screen/result.json',pin['sha256']);screen=json.loads(p.read_text())
        assert screen['separator']==pin['separator']
        row=next(r for r in screen['rows'] if r['source_id']=='1592523')
        for label in ['C','X']:
            mix=mixes[label];stems={k:read(p.parent,v) for k,v in row['outputs'][label].items()}
            native_sum=stems['vocal']+stems['accompaniment'];delta=native_sum-mix
            total=float(np.mean(delta*delta));dc=float(np.mean(delta))
            records.append(dict(separator=pin['separator'],label=label,
                source_id='1592523',item_id=row['item_id'],group=row['group'],vocal_class=row['vocal_class'],
                mixture=stats(mix,mix),stems={k:stats(v,mix) for k,v in stems.items()},
                native_sum=stats(native_sum,mix),native_resum_d_recorded=row['native_resum_d'] if label=='C' else None,
                residual_mean=dc,residual_rms=total**.5,
                residual_dc_energy_fraction=dc*dc/total if total>0 else None,
                expected_extra_mean_from_four_stem_denormalization=3*float(np.mean(mix)),
                individual_nonvocal_stems='NOT_SAVED: prior screen retained only their native sum',
                waveform_pins=row['outputs'][label],screen_sha256=pin['sha256']))
    out=Path('v29-train-outlier');out.mkdir(exist_ok=False)
    result=dict(status='COMPLETE_V29_TRAIN_OUTLIER_DIAGNOSTIC',source_id='1592523',
        official_split='train',stage_sha256=spec['stage_sha256'],source_hashes=spec['source_hashes'],
        records=records,model_calls=0,new_test_compute=False,source_exclusions=0,
        packages={p:md.version(p) for p in ['numpy','soundfile']},wall_s=time.perf_counter()-start)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({'status':result['status'],'records':len(records),'model_calls':0}),flush=True)


if __name__=='__main__':raise RuntimeError('Use committed package')
