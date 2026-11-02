"""Preselected keyboard validation control, never replace the problematic demo."""
import csv
import json
import subprocess
import time
from pathlib import Path
import numpy as np
import torch
from msr_lab.common import load_audio,save_audio,digest,write_json
from msr_lab.models import ModelStore
from msr_lab.metrics import metrics


def main():
    out=Path('results/v2/keyboards-control-20261102')
    if (out/'run.json').exists():raise FileExistsError('Do not overwrite control experiment')
    selection=json.loads((out/'selection.json').read_text())
    for row in selection['files']:
        if digest(row['relative_path'])!=row['sha256']:raise ValueError('Control input changed')
    x=load_audio(out/'audio/mixture.flac');ref=load_audio(out/'audio/target.flac')
    torch.set_num_threads(4);torch.manual_seed(203);start=time.perf_counter()
    store=ModelStore('cpu',5.,cache_size=2,amp=False);timings=[]
    def execute(name,data):
        store.load(name);t=time.perf_counter();value=store.run(name,data)
        timings.append({'model':name,'seconds':time.perf_counter()-t});return value
    direct=execute('key_mss',x);den=execute('denoise',x);pre=execute('key_mss',den)
    rows=[]
    for method,data in [('target',ref),('direct_key',direct),('denoise_then_key',pre)]:
        rows.append({'method':method,'rms_dbfs':float(20*np.log10(max(np.sqrt(np.mean(data.astype('float64')**2)),1e-15))),
            'peak':float(np.abs(data).max()),'frames':data.shape[-1],**metrics(data,ref)})
        if method!='target':save_audio(out/'audio'/(method+'.wav'),data)
    for filename,records in [('measurements.csv',rows),('timings.csv',timings)]:
        f=(out/filename).open('w',newline='');w=csv.DictWriter(f,list(records[0]));w.writeheader();w.writerows(records);f.close()
    write_json(out/'run.json',{'completed':True,'split':'validation','demo_ground_truth_available':False,
        'code_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'selection_sha256':digest(out/'selection.json'),
        'device':'cpu','precision':'fp32','threads':4,'chunk_seconds':5,'elapsed_seconds':time.perf_counter()-start,
        'checkpoint_sha256':digest('checkpoints/key_mss.pth'),'command':'python scripts/run_keyboard_control.py',
        'interpretation':'Positive control only; cannot establish absence or correctness of keyboards in nb_Vocals_054'})
    print(json.dumps(rows,indent=2),flush=True)


if __name__=='__main__':main()
