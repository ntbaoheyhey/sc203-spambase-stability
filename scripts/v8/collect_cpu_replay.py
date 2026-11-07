"""Collect one CPU replay without consuming or charging GPU."""
import argparse,subprocess,sys
from pathlib import Path
from sonic_refine.common import read_json,write_json,sha,now
from sonic_panel.kaggle_accounts import authenticate
OUT=Path('outputs/v8_20261107T051659Z')
def main(index):
    folder=OUT/f'r2-s{index}/cpu-replay';ref=read_json(folder/'identity-verified.json')['kernel']
    api=authenticate(ref.split('/')[0]);status=api.kernels_status(ref).status.name
    write_json(folder/'remote-status.json',{'utc':now(),'kernel':ref,'status':status})
    print({'kernel':ref,'status':status},flush=True)
    if status not in ['COMPLETE','ERROR']:return
    dest=folder/'download';prefix=str(folder/'result')+'/'
    if not (dest/'transfer.json').exists():subprocess.run([sys.executable,'scripts/v8/fetch_output.py','--kernel',ref,'--out',str(dest),'--prefix',prefix,'--workers','4'],check=True)
    evidence=dest/prefix
    for name,item in read_json(evidence/'artifact-manifest.json')['files'].items():assert sha(evidence/name)==item['sha256']
    assert read_json(evidence/'session.json')['gpu_enabled'] is False
    if not (folder/'collection.json').exists():write_json(folder/'collection.json',{'utc':now(),'status':'hash_verified','evidence':str(evidence),'artifact_manifest_sha256':sha(evidence/'artifact-manifest.json'),'gpu_charge':0})
    print({'collected':str(evidence),'replay_present':(evidence/'replay.json').exists()})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();main(a.index)
