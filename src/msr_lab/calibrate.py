"""Fit one blend coefficient on validation outputs, never on the challenge test set."""
import argparse
from collections import defaultdict
from pathlib import Path
import numpy as np
from .common import ROOT,read_jsonl,write_json,load_audio,digest
from .metrics import metrics

def main():
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();run=Path(a.run);rows=read_jsonl(run/'manifest.jsonl')
    if not rows or any(r['split']!='validation' for r in rows):raise ValueError('Only a validation manifest is permitted')
    if len({r['stem'] for r in rows})!=1:raise ValueError('Calibrate one stem at a time')
    grid=[0.,.25,.5,.75,1.];scores=defaultdict(lambda:defaultdict(list))
    for r in rows:
        folder=run/'audio'/r['clip_id'];base=load_audio(folder/'base.wav');full=load_audio(folder/'full.wav')
        target=load_audio(ROOT/r['target'])
        for alpha in grid:
            score=metrics((1-alpha)*base+alpha*full,target)
            if score['active']:scores[alpha][r['group_id']].append(score['si_sdr_db'])
    means={k:float(np.mean([np.mean(v) for v in gs.values()])) for k,gs in scores.items()}
    if not means: raise ValueError('No active validation targets')
    best=max(grid,key=lambda k:means[k]) # tie favors simpler, smaller alpha
    write_json(a.out,dict(alpha=best,grid=grid,validation_group_mean_si_sdr=means,
       selection_split='validation',selection_metric='group-mean SI-SDR',stem=rows[0]['stem'],
       manifest_sha256=digest(run/'manifest.jsonl'),n_groups=len({r['group_id'] for r in rows}),
       target_hashes=sorted({r['target_sha256'] for r in rows}),
       note='Validation-selected scalar interpolation, not a newly trained restoration network'))
    print('Selected alpha',best,means)
if __name__=='__main__':main()
