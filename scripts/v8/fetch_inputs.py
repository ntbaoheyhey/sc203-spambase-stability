"""Fetch only the sealed v8 cohort and the upstream CLAP checkpoint; resumable."""
import hashlib,json,shutil,time,urllib.request,fcntl,threading
REQUEST_LOCK=threading.Lock()
LAST_REQUEST=0.0
RATE_LIMITED=threading.Event()

def paced_open(url,timeout):
    global LAST_REQUEST
    with REQUEST_LOCK:
        time.sleep(max(0,2.0-(time.monotonic()-LAST_REQUEST)))
        LAST_REQUEST=time.monotonic()
    try:
        return urllib.request.urlopen(url,timeout=timeout)
    except urllib.error.HTTPError as error:
        if error.code==429:RATE_LIMITED.set()
        raise
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from sonic_refine.common import DATA_REV,read_json,read_jsonl,write_json,sha,digest,now
from sonic_refine.data import viewer_row
from sonic_v8.audio_io import inspect_audio,load_audio
OUT=Path('outputs/v8_20261107T051659Z')
PIN={'repo':'lukewys/laion_clap','revision':'b3708341862f581175dba5c356a4ebf74a9b6651',
     'filename':'630k-audioset-best.pt','sha256':'8053c9775516af2f4902e1e8281e356cc1bf7a85e8b761908170767b77c3f037','bytes':1863587645,
     'architecture':'HTSAT-tiny','laion_clap_version':'1.1.7'}

def fetch(row):
    if RATE_LIMITED.is_set():return {'id':row['id'],'status':'blocked_rate_limit'}
    if Path('STOP').exists(): return {'id':row['id'],'status':'stopped'}
    folder=OUT/'inputs/audio'/row['id'];folder.mkdir(parents=True,exist_ok=True)
    receipt=folder/'audio.json'
    if receipt.exists():
        p=read_json(receipt)
        assert p['row_sha256']==digest(row) and all(sha(folder/k)==v for k,v in p['files'].items())
        return p
    existing_errors=list(folder.glob('fetch-error-*.json'))
    for attempt in range(3):
        try:
            remote=None;files={};pcm={};formats={}
            for key,name in [('input_flac','input.flac'),('gt_flac','target.flac')]:
                p=folder/name
                if not p.exists():
                    tmp=p.with_suffix('.part')
                    valid_partial=False
                    if tmp.exists():
                        try:
                            inspect_audio(tmp);valid_partial=True
                        except Exception:
                            pass
                    if not valid_partial:
                        if remote is None:
                            with REQUEST_LOCK:
                                time.sleep(2)
                                remote=viewer_row(row)
                        with paced_open(remote[key][0]['src'],timeout=90) as response,tmp.open('wb') as stream:
                            shutil.copyfileobj(response,stream)
                    inspect_audio(tmp)
                    shutil.copyfile(tmp,p)  # retain original partial as diagnostic evidence
                audio,formats[name]=inspect_audio(p)
                files[name]=sha(p);pcm[name]=hashlib.sha256(audio.tobytes()).hexdigest()
            record={'utc':now(),'id':row['id'],'source_id':row['source_id'],'row_sha256':digest(row),
                    'revision':DATA_REV,'files':files,'pcm_sha256':pcm,'formats':formats,'status':'verified_unscored'}
            write_json(receipt,record);return record
        except Exception as e:
            write_json(folder/f'fetch-error-{len(existing_errors)+attempt}.json',{'utc':now(),'error_type':type(e).__name__,'http_status':getattr(e,'code',None)})
            if getattr(e,'code',None)==429:RATE_LIMITED.set();return {'id':row['id'],'status':'blocked_rate_limit'}
            if attempt==2: return {'id':row['id'],'status':'blocked','error_type':type(e).__name__}
            time.sleep(20*(attempt+1))

def main():
    lock=(OUT/'inputs/.fetch.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    rows=read_jsonl(OUT/'r2-manifest.jsonl');records=[]
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[pool.submit(fetch,r) for r in rows]
        for f in as_completed(futures):
            records.append(f.result());write_json(OUT/'inputs/progress.json',{'utc':now(),'completed':len(records),'expected':len(rows),'blocked':sum(r['status'].startswith('blocked') for r in records)})
            if len(records)%20==0: print('audio',len(records),'/',len(rows),flush=True)
    write_json(OUT/'inputs'/('fetch-result-'+str(time.time_ns())+'.json'),{'utc':now(),'records':records})
    if any(r['status']!='verified_unscored' for r in records): raise RuntimeError('Input fetch blocked; inspect per-ID receipts')
    seen={}
    for r in records:
        p=r['pcm_sha256']['target.flac']
        if p in seen and seen[p]!=r['source_id']: raise ValueError('Duplicate target across source IDs')
        seen[p]=r['source_id']
    write_json(OUT/'inputs/verification.json',{'utc':now(),'status':'verified','manifest_sha256':sha(OUT/'r2-manifest.jsonl'),
       'files':{f"audio/{r['id']}/{k}":v for r in records for k,v in r['files'].items()},'unique_sources':len(records),'new_metrics_computed':False})

if __name__=='__main__': main()
