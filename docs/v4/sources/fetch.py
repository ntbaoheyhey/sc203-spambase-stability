"""Fetch only small public source pages, never models or datasets."""
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parent
LIMIT = 12 * 1024 * 1024

def fetch(pair):
    key, url = pair
    row = dict(key=key, url=url, accessed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'SC203-research-source-verification/4.0'})
        with urllib.request.urlopen(req, timeout=45) as response:
            body = response.read(LIMIT+1)
            if len(body)>LIMIT:
                raise ValueError('Source exceeds 12 MiB cap; no artifact saved')
            row.update(http_status=response.status, final_url=response.url,
                       content_type=response.headers.get('Content-Type'), bytes=len(body),
                       sha256=hashlib.sha256(body).hexdigest(), verified_access=True)
        suffix = '.pdf' if body.startswith(b'%PDF') else '.html'
        path = ROOT/(key+suffix)
        path.write_bytes(body)
        row['path']=str(path.relative_to(ROOT.parents[2]))
    except Exception as exc:
        row.update(verified_access=False, error=repr(exc))
    return row

if __name__=='__main__':
    pairs = json.loads(Path(sys.argv[1]).read_text())
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for row in pool.map(fetch, pairs):
            with (ROOT/'access.jsonl').open('a') as handle:
                handle.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(json.dumps(row,ensure_ascii=False))
