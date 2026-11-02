"""Validation-only inference; reuse and verify preserved pilot control waveforms."""
import argparse
import csv
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import torch
from msr_lab.common import ROOT, digest, read_jsonl, load_audio, save_audio, write_json
from msr_lab.metrics import metrics
from msr_lab.models import ModelStore
from msr_lab.order import reversed_orders


def write_csv(path, rows):
    f=path.open('w',newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows);f.close()


def main():
    p=argparse.ArgumentParser();p.add_argument('--pilot-root',type=Path,required=True)
    p.add_argument('--config',type=Path,default=Path('configs/order_validation.json'))
    a=p.parse_args();config=json.loads(a.config.read_text());manifest=read_jsonl(config['manifest'])
    if len(manifest)!=config['expected_validation_clips'] or any(r['split']!='validation' for r in manifest):
        raise ValueError('Only fixed validation manifest is allowed')
    old=read_jsonl(a.pilot_root/'results/pilot_validation/scores.jsonl')
    lookup={(r['clip_id'],r['method']):r for r in old}
    for row in manifest:
        for key in ['mixture','target']:
            if digest(ROOT/row[key])!=row[key+'_sha256']:raise ValueError('Input hash mismatch')
        for method in config['reused_methods']:
            if not (a.pilot_root/'results/pilot_validation/audio'/row['clip_id']/(method+'.wav')).is_file():
                raise ValueError('Missing original waveform')
    out=Path('results/v2')/config['run_id'];out.mkdir(parents=True,exist_ok=False)
    torch.set_num_threads(config['threads']);torch.manual_seed(config['seed']);np.random.seed(config['seed'])
    start=time.perf_counter()
    provenance={'config':config,'config_sha256':digest(a.config),'manifest_sha256':digest(config['manifest']),
        'code_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        'started_utc':datetime.now(timezone.utc).isoformat(),'completed':False,
        'command':'python scripts/run_order_validation.py --pilot-root <original-pilot> --config configs/order_validation.json'}
    write_json(out/'run.json',provenance)
    store=ModelStore('cpu',config['chunk_seconds'],cache_size=3,amp=False)
    scores,timings,hashes=[],[],[]
    for row in manifest:
        clip=row['clip_id'];target=load_audio(ROOT/row['target']);mixture=load_audio(ROOT/row['mixture']);reused={}
        for method in config['reused_methods']:
            path=a.pilot_root/'results/pilot_validation/audio'/clip/(method+'.wav')
            reused[method]=load_audio(path);hashes.append({'clip_id':clip,'method':method,'sha256':digest(path),'source':'original_pilot_saved_waveform'})
            actual=metrics(reused[method],target)
            if abs(actual['si_sdr_db']-lookup[clip,method]['si_sdr_db'])>1e-6:raise ValueError('Original metric mismatch')
            scores.append({'clip_id':clip,'condition':row['condition'],'group_id':row['group_id'],'method':method,'source':'reused_pilot_waveform','split':'validation',**actual})
        print('Starting',clip,flush=True)
        predictions,stages=reversed_orders(store,mixture,reused['base']);timings.extend({'clip_id':clip,**r} for r in stages)
        for method,data in predictions.items():
            scores.append({'clip_id':clip,'condition':row['condition'],'group_id':row['group_id'],'method':method,'source':'new_cpu_inference','split':'validation',**metrics(data,target)})
            save_audio(out/'audio'/clip/(method+'.wav'),data)
        for filename,rows in [('scores.csv',scores),('timings.csv',timings),('reused_hashes.csv',hashes)]:write_csv(out/filename,rows)
        write_json(out/'progress.json',{'completed_clips':len(timings)//4,'last_clip':clip,'elapsed_seconds':time.perf_counter()-start})
        print('Finished',clip,'elapsed',round(time.perf_counter()-start,2),flush=True)
    provenance.update(completed=True,completed_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start)
    write_json(out/'run.json',provenance)


if __name__=='__main__':main()
