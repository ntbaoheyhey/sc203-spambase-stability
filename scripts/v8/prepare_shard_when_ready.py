"""Wait for local input receipts, verify them, then prepare one private dataset."""
import argparse,subprocess,time
from pathlib import Path
from sonic_refine.common import read_jsonl,now,write_json
OUT=Path('outputs/v8_20261107T051659Z')
SCIENCE='../../.venv/bin/python'
CONTROL='../sonicmaster-kaggle/.qa/kaggle-control/bin/python'
def main(index):
    rows=read_jsonl(OUT/'r2-manifest.jsonl')[(index-1)*237:index*237]
    while True:
        if Path('STOP').exists():return
        ready=sum((OUT/'inputs/audio'/r['id']/'audio.json').exists() for r in rows)
        if ready==237:break
        time.sleep(30)
    subprocess.run([SCIENCE,'scripts/v8/verify_inputs_shard.py','--index',str(index)],check=True)
    if Path('STOP').exists():return
    subprocess.run([CONTROL,'scripts/v8/private_inputs_shard.py','--index',str(index)],check=True)
    write_json(OUT/f'input-preparation-s{index}.json',{'utc':now(),'status':'packaged_upload_attempt_completed','note':'Read remote verified.json before GPU submission; no GPU submitted by this helper.'})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();main(a.index)
