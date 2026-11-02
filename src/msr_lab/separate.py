"""One mixed recording -> eight restored estimates, using published X-LANCE weights."""
import argparse
from pathlib import Path
import time
import os
import torch
from .common import ROOT, STEMS, SR, load_audio, save_audio, write_json
from .models import ModelStore,dereverb_with_guard

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',required=True);p.add_argument('--out',required=True)
    p.add_argument('--stems',nargs='+',choices=list(STEMS),default=list(STEMS))
    p.add_argument('--device',choices=['cpu','cuda'],default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--chunk',type=float,default=10.);p.add_argument('--threads',type=int,default=4)
    p.add_argument('--no-denoise',action='store_true');p.add_argument('--no-dereverb',action='store_true');p.add_argument('--amp',action='store_true')
    a=p.parse_args();torch.set_num_threads(a.threads)
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    if any((out/(s+'.wav')).exists() for s in a.stems):raise FileExistsError('Choose a fresh output folder')
    store=ModelStore(a.device,a.chunk,cache_size=1,amp=a.amp)
    x=load_audio(a.input);start=time.perf_counter()
    if not a.no_denoise:x=store.run('denoise',x)
    guards={}
    for stem in a.stems:
        y=store.separator(stem,x)
        if stem=='vocals' and not a.no_dereverb:y,guards[stem]=dereverb_with_guard(store,y)
        save_audio(out/(stem+'.wav'),y)
        print('Saved',stem,flush=True)
    write_json(out/'run.json',dict(input=Path(os.path.relpath(Path(a.input).resolve(),ROOT)).as_posix(),input_path_base='project_root',stems=a.stems,sample_rate=SR,
       output_description='Estimates of unprocessed source groups; recovery is not uniquely identifiable',
       denoise=not a.no_denoise,dereverb=not a.no_dereverb,guards=guards,chunk_seconds=a.chunk,
       wall_seconds_including_loading=time.perf_counter()-start,device=a.device,amp=a.amp,threads=a.threads,pins=store.pins))
if __name__=='__main__':main()
