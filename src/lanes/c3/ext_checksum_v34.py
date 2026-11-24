"""Read the versioned open MUSDB18-HQ file; verify its published whole-file digest before extraction."""
import hashlib
import json
import re
import sys
import time
from pathlib import Path


def download(url,path,expected_bytes,expected_md5,*,progress,chunk_bytes,max_failures,max_seconds,max_requests):
    import requests
    if expected_md5!='12d4f2ecd55245a4688754dd76363103' or expected_bytes!=22656664047:
        raise ValueError('Unexpected public MUSDB18-HQ release')
    start=time.monotonic();offset=0;failures=0;digest=hashlib.md5()
    with path.open('xb') as target:
        for attempt in range(1,max_requests+1):
            if offset==expected_bytes:break
            if time.monotonic()-start>max_seconds:raise TimeoutError('Download time limit')
            end=min(offset+chunk_bytes,expected_bytes)-1
            headers={'Accept-Encoding':'identity','Range':f'bytes={offset}-{end}'}
            try:
                with requests.get(url,headers=headers,timeout=(30,120),stream=True) as response:
                    response.raise_for_status()
                    if response.headers.get('Content-Encoding','identity')!='identity':
                        raise ValueError('Unexpected content encoding')
                    if response.status_code==206:
                        match=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',response.headers.get('Content-Range',''))
                        if not match:raise ValueError('No exact Content-Range')
                        left,right,total=map(int,match.groups())
                        if left!=offset or right> end or right<left or total!=expected_bytes:
                            raise ValueError(f'Origin returned {left}-{right}/{total} for {offset}-{end}')
                    elif response.status_code==200 and offset==0:
                        right=expected_bytes-1
                    else:raise ValueError('Unexpected response for a nonzero byte offset')
                    for block in response.iter_content(1024*1024):
                        if offset+len(block)>right+1:raise ValueError('Response exceeds declared range')
                        target.write(block);digest.update(block);offset+=len(block)
                    if offset!=right+1:raise requests.exceptions.ChunkedEncodingError('Incomplete response')
                    failures=0
                if attempt%8==0 or offset==expected_bytes:
                    progress(dict(bytes_preserved=offset,requests=attempt))
            except requests.RequestException as exc:
                status=getattr(getattr(exc,'response',None),'status_code',None)
                if status is not None and status not in (408,429,500,502,503,504):raise
                failures+=1
                if failures>=max_failures:raise
                from email.utils import parsedate_to_datetime
                from datetime import datetime,timezone
                wait=exc.response.headers.get('Retry-After') if exc.response is not None else None
                if wait:
                    try:delay=float(wait)
                    except ValueError:delay=(parsedate_to_datetime(wait)-datetime.now(timezone.utc)).total_seconds()
                else:delay=min(60,5*2**(failures-1))
                if delay+time.monotonic()-start>=max_seconds:raise TimeoutError('Cooldown exceeds remaining session')
                time.sleep(max(0,delay))
    if offset!=expected_bytes or digest.hexdigest()!=expected_md5:
        raise ValueError('Whole-archive checksum or length mismatch before extraction')
    return dict(bytes=offset,md5=expected_md5,transport='Versioned Zenodo release and published full MD5',requests=attempt)


def main(spec,out):
    for name,body in spec.pop('files').items():
        p=Path(name);assert name.startswith('src/lanes/c3/') and '..' not in p.parts
        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.stage_ext_v33 import main as stage
    stage(spec,downloader=download)
