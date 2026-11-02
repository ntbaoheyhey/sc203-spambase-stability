"""Factorial ablation with immutable run settings and per-clip resume."""
import argparse
import csv
import json
import platform
import time
from pathlib import Path
import numpy as np
import torch
from .common import ROOT, SR, STEMS, UFORMER, digest, paired_audio, save_audio, read_jsonl, write_json, write_jsonl
from .models import ModelStore, dereverb_with_guard
from .metrics import metrics

def timed(function,*args):
    if torch.cuda.is_available(): torch.cuda.synchronize()
    start=time.perf_counter();value=function(*args)
    if torch.cuda.is_available(): torch.cuda.synchronize()
    return value,time.perf_counter()-start

def run(manifest,out,methods,device,chunk,threads,amp,save,alpha_path=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=read_jsonl(manifest)
    if not rows: raise ValueError('Empty manifest')
    if len({r['clip_id'] for r in rows})!=len(rows): raise ValueError('Duplicate clip IDs')
    torch.set_num_threads(threads);torch.manual_seed(203);np.random.seed(203)
    settings=dict(manifest_sha256=digest(manifest),methods=methods,device=device,chunk_seconds=chunk,
                  threads=threads,amp=amp,sample_rate=SR,torch=torch.__version__,platform=platform.platform(),
                  alpha_sha256=digest(alpha_path) if alpha_path else None,
                  artifact_pins=json.loads((ROOT/'configs/artifact_pins.json').read_text()))
    if (out/'settings.json').exists():
        if json.loads((out/'settings.json').read_text())!=settings: raise ValueError('Run settings changed; use a fresh output directory')
    else: write_json(out/'settings.json',settings)
    write_jsonl(out/'manifest.jsonl',rows)
    alpha=None
    if 'blend' in methods:
        if not alpha_path: raise ValueError('blend needs --alpha from validation only')
        calibration=json.loads(Path(alpha_path).read_text());alpha=calibration['alpha']
        if calibration['selection_split']!='validation': raise ValueError('Calibration must use validation data')
        if any(r['stem']!=calibration['stem'] for r in rows):raise ValueError('Blend coefficient is only valid for its calibrated stem')
        if any(r['target_sha256'] in calibration['target_hashes'] for r in rows): raise ValueError('Calibration/evaluation target overlap')
    store=ModelStore(device,chunk,cache_size=3,amp=amp)
    need_base=any(m in methods for m in ['base','post','blend'])
    need_pre=any(m in methods for m in ['pre','full','blend'])
    # Explicitly preload used models. Timing excludes loading/download, includes OLA and inference.
    required=set()
    for r in rows:
        if any(m!='mixture' and m!='uformer' for m in methods): required.update(STEMS[r['stem']][1])
        if 'uformer' in methods:
            if r['stem'] not in UFORMER: raise ValueError('U-Former does not expose distinct drums/percussion heads')
            required.add('uformer_'+UFORMER[r['stem']])
    if need_pre: required.add('denoise')
    if any(m in methods for m in ['post','full','blend']) and any(r['stem']=='vocals' for r in rows):required.add('dereverb')
    # Download once. Do not retain every instrument model on the GPU.
    from .download import fetch,hf_url
    for name in sorted(required):
        if name.startswith('uformer_'): continue
        fetch(hf_url('chenxie95/xlance-msr-ckpt',store.pins['xlance_checkpoint_revision'],name+'.pth'),ROOT/'checkpoints'/f'{name}.pth')
    all_results=[]
    for i,r in enumerate(rows):
        path=out/'cache'/f"{r['clip_id']}.json"
        if path.exists(): all_results.extend(json.loads(path.read_text()));continue
        mix,target,length_audit=paired_audio(ROOT/r['mixture'],ROOT/r['target'])
        stem=r['stem'];preds={'mixture':mix};times={'mixture':0.};guard={};stage_times={}
        # Loading is outside each timed region, including when eviction occurs.
        def separate(x):
            total=0.
            for name in STEMS[stem][1]:
                store.load(name);x,dt=timed(store.run,name,x);total+=dt
            return x,total
        if need_base:
            preds['base'],times['base']=separate(mix)
        if need_pre:
            store.load('denoise');den,dt=timed(store.run,'denoise',mix)
            preds['pre'],sep_t=separate(den);times['pre']=dt+sep_t
            stage_times['denoise_seconds']=dt
        if any(m in methods for m in ['post','full','blend']):
            for src,dst in [('base','post'),('pre','full')]:
                if src not in preds:continue
                if stem=='vocals':
                    store.load('dereverb');(preds[dst],guard[dst]),dt=timed(dereverb_with_guard,store,preds[src])
                else:preds[dst]=preds[src];guard[dst]=False;dt=0.
                times[dst]=times[src]+dt
        if 'uformer' in methods:
            name='uformer_'+UFORMER[stem];store.load(name)
            preds['uformer'],times['uformer']=timed(store.run,name,mix)
        if 'blend' in methods:
            preds['blend']=(1-alpha)*preds['base']+alpha*preds['full']
            times['blend']=times['base']+times['full']
        clip_results=[]
        for method in methods:
            y=preds[method];score=metrics(y,target)
            row={**r,'method':method,**score,**length_audit,'seconds':times[method],
                 'audio_seconds':mix.shape[-1]/SR,'rtf':times[method]/(mix.shape[-1]/SR),
                 'guard_triggered':guard.get(method,False),'output_peak':float(np.max(np.abs(y))),**stage_times}
            clip_results.append(row)
            if save: save_audio(out/'audio'/r['clip_id']/f'{method}.wav',y)
        if save:
            save_audio(out/'audio'/r['clip_id']/'target.wav',target)
            if 'mixture' not in methods: save_audio(out/'audio'/r['clip_id']/'mixture.wav',mix)
        write_json(path,clip_results);all_results.extend(clip_results)
        write_jsonl(out/'scores.jsonl',all_results)
        print(f"[{i+1}/{len(rows)}] {r['clip_id']} "+', '.join(f"{x['method']} SI-SDR={x['si_sdr_db']:.2f}" if x['active'] else x['method']+' inactive' for x in clip_results),flush=True)
    write_jsonl(out/'scores.jsonl',all_results)
    fields=sorted(set().union(*(x.keys() for x in all_results)))
    with (out/'scores.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fields);writer.writeheader();writer.writerows(all_results)
    return all_results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--manifest',required=True);p.add_argument('--out',required=True)
    p.add_argument('--methods',nargs='+',choices=['mixture','uformer','base','pre','post','full','blend'],default=['mixture','base','pre','post','full'])
    p.add_argument('--device',choices=['cpu','cuda'],default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--chunk',type=float,default=10.);p.add_argument('--threads',type=int,default=4)
    p.add_argument('--amp',action='store_true');p.add_argument('--save-audio',action='store_true');p.add_argument('--alpha')
    a=p.parse_args();run(a.manifest,a.out,a.methods,a.device,a.chunk,a.threads,a.amp,a.save_audio,a.alpha)
if __name__=='__main__':main()
