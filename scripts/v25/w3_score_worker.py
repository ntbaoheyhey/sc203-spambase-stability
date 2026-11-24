"""Pinned descriptive W3 metrics; independent repeat forwards, no labels or tuning."""
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import time

ATTRIBUTES = ['clarity','bright','dark','airy','warm','boom','mud','vocal',
              'xband','mic','small','big','mix','real','volume','clip','stereo','comp','punch']


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only computation'
    import numpy as np
    import soundfile as sf
    import torch
    from metric_runtime import Metrics, sha, FRAMES
    import ablation_metrics
    from segments import local_pair, WindowVisqol
    from runlog import append_run, FIELDS
    torch.set_num_threads(2)
    start=time.perf_counter();out=Path('w3-score');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    matches=[p for p in Path('/kaggle/input').rglob('w1-audio/result.json') if sha(p)==spec['w1_sha256']]
    assert len(matches)==1
    parent=json.loads(matches[0].read_text())
    assert parent['n_items']==192 and parent['sample_sha256']==spec['sample_sha256']
    assert parent['engine']=='EXACT' and parent['vae_precision']=='FP32'
    indexed={r['item_id']:r for r in parent['rows']}
    def scratch(_root,_request,calc):
        with tempfile.TemporaryDirectory(prefix='visqol-',dir=out) as d:return calc(Path(d))
    ablation_metrics.sealed=scratch
    evaluator=Metrics(spec,learned=True);extra=ablation_metrics.Extras(evaluator,spec)
    visqol_window=WindowVisqol(extra.binary,extra.model)
    @dataclass
    class Config:
        mode:str='EXACT';persistent:bool=True;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=10;solver:str='Euler';guidance:float=1.;seed:int=0
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=True;stitch:str='official'
    def write(name,row):
        with (out/name).open('a') as f:f.write(json.dumps(row,allow_nan=False)+'\n')
    def clean_number(value):
        return float(value) if value is not None and np.isfinite(value) else None
    signatures={};repeat_checks=[];n_whole=0;n_segment=0
    for entry in spec['entries']:
        item=indexed[entry['item_id']];waves={}
        for arm in ['C','X','V','Cv','S']:
            pin=item['arms'][arm];path=matches[0].parent/pin['file'];assert sha(path)==pin['sha256']
            wave,sr=sf.read(path,always_2d=True,dtype='float64')
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            assert pin['valid_frames']>=FRAMES
            if arm in ['V','Cv','S']:assert np.all(wave[FRAMES:]==0)
            waves[arm]=wave[:FRAMES]
        with tempfile.TemporaryDirectory(prefix='audio-',dir=out) as d:
            paths={}
            for arm,wave in waves.items():
                paths[arm]=Path(d)/(arm+'.wav');sf.write(paths[arm],wave,44100,subtype='FLOAT')
            for arm,wave in waves.items():
                begin=time.perf_counter();reference=waves['C']
                # Direct calls deliberately bypass all score caches, including repeats.
                scalar=evaluator.ns['scalar'](wave,reference,ATTRIBUTES)
                assert set(scalar)==set(ATTRIBUTES)|{'ssim','kl_x1000'}
                axes={k:float(v) for k,v in evaluator.pq.forward([dict(path=str(paths[arm]))])[0].items()}
                assert set(axes)=={'PQ','PC','CE','CU'} and all(np.isfinite(v) for v in axes.values())
                vq=extra.visqol(paths[arm],paths['C']);embedding=evaluator.clap(wave)
                assert np.isfinite(embedding).all() and np.isfinite(vq['value'])
                values=dict(mel_ssim=clean_number(scalar['ssim']),kl_x1000=clean_number(scalar['kl_x1000']),
                    **axes,visqol=vq,attributes={k:clean_number(scalar[k]) for k in ATTRIBUTES},
                    local={k:clean_number(v) for k,v in local_pair(wave,reference).items()},clap=embedding)
                missing=[k for k in ATTRIBUTES if values['attributes'][k] is None]
                identity=dict(item_id=item['item_id'],source_id=item['source_id'],cell=item['cell'],
                    arm=arm,repeat_id=entry.get('repeat_id'),valid_frames=FRAMES,trim_frames=2040,
                    audio_sha256=item['arms'][arm]['sha256'],reference_sha256=item['arms']['C']['sha256'])
                whole=dict(**identity,values=values,missing_attributes=missing,
                    missing_reason='pinned_function_nonfinite' if missing else None,
                    fad_status='SET_LEVEL_ONLY_FROM_SAVED_CLAP',automatic_labels=False)
                write('per_item.jsonl',whole);n_whole+=1
                segment_values=[]
                for left in range(0,30,5):
                    aa=wave[left*44100:min((left+5)*44100,FRAMES)];bb=reference[left*44100:min((left+5)*44100,FRAMES)]
                    scalar_segment=evaluator.ns['scalar'](aa,bb,[])
                    path=Path(d)/(arm+'-segment.wav');sf.write(path,aa,44100,subtype='FLOAT')
                    segment=dict(start_s=left,frames=len(aa),mel_ssim=clean_number(scalar_segment['ssim']),
                        kl_x1000=clean_number(scalar_segment['kl_x1000']),
                        pq=float(evaluator.pq.forward([dict(path=str(path))])[0]['PQ']),
                        visqol=visqol_window(aa,bb,44100),
                        local={k:clean_number(v) for k,v in local_pair(aa,bb).items()})
                    write('per_5s.jsonl',dict(**identity,**segment));segment_values.append(segment);n_segment+=1
                local_values=[]
                for left in range(30):
                    aa=wave[left*44100:min((left+1)*44100,FRAMES)];bb=reference[left*44100:min((left+1)*44100,FRAMES)]
                    segment=dict(start_s=left,frames=len(aa),**{k:clean_number(v) for k,v in local_pair(aa,bb).items()})
                    write('local_1s.jsonl',dict(**identity,**segment));local_values.append(segment)
                payload=dict(values=values,segments=segment_values,local=local_values)
                key=(item['item_id'],arm)
                if entry.get('repeat_id'):
                    assert key in signatures,'Original must precede its independent repeat'
                    repeat_checks.append(dict(item_id=item['item_id'],arm=arm,repeat_id=entry['repeat_id'],
                        identical=signatures[key]==payload,independent_forwards=True))
                else:signatures[key]=payload
                append_run(out/'RUN_REGISTRY.csv',spec,Config(),
                    dict(id=item['item_id']+':'+arm+':'+str(entry.get('repeat_id') or 'original'),
                         source_id=item['source_id'],official_split='test'),time.perf_counter()-begin,
                    dict(operation='W3_pinned_CPU_metrics',arm=arm,repeat_id=entry.get('repeat_id'),
                         engine='EXACT' if arm=='S' else 'FP32' if arm in ['V','Cv'] else 'dataset',
                         metric_binding=evaluator.binding,common_frames=FRAMES,scoring_gpu_h=0))
                print('W3_SCORED',entry['item_id'],arm,entry.get('repeat_id'),round(time.perf_counter()-begin,3),flush=True)
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w3-score/per_item.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(registry)
    (out/'repeat_checks.json').write_text(json.dumps(repeat_checks,indent=2)+'\n')
    result=dict(status='COMPLETE_W3_'+spec['phase'].upper(),n_sources=len({r['item_id'] for r in spec['entries']}),
        n_entries=len(spec['entries']),n_whole=n_whole,n_5s=n_segment,
        repeat_count=len(repeat_checks),repeats_identical=all(r['identical'] for r in repeat_checks),
        wall_s=time.perf_counter()-start,gpu_h=0,evaluator='pinned singleton CPU FP32',
        metric_binding=evaluator.binding,source_hashes=spec['source_hashes'],sample_sha256=spec['sample_sha256'],
        repeat_manifest_sha256=spec['repeats_sha256'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        per_item_sha256=sha(out/'per_item.jsonl'),per_5s_sha256=sha(out/'per_5s.jsonl'),
        labels_produced=0,training_steps=0,fad_status='PENDING_SET_LEVEL_AGGREGATION')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
