"""Recover the scalar prefix of the cancelled 20-source blend pass without fetching CLAP vectors."""
import json
import math
import re
from collections import Counter

from devfit32_inputs_v34 import OUT, cohort
from guard_c3 import guard
from kaggle_access import authenticate, output_pages

REF = 'cementtttt/sc203-c3-v34-blend32-recovery-r1'
PLAN = '2ce48fe95fb730fcc4b2e70fe3d3c5a96cde540b70b8542bf4edf72f6af283af'
TARGET = OUT/'devfit32_v34'/REF.split('/')[1]/'scalars.jsonl'
ARMS = {'M1', *[f'BLEND_{i:02d}' for i in range(1,10)]}


def scalar_prefix(read_range, total, confirmed, min_row, header):
    """Read bulk confirmed rows, then identify each subsequent component before its values."""
    field = re.compile(rb'"component": "([^"]+)"')
    found, pending = [], b''
    offset = 0
    while True:
        line, sep, tail = pending.partition(b'\n')
        if sep:
            found.append(line+sep)
            pending = tail
            continue
        if offset == total:
            return b''.join(found), len(pending)
        if len(found) < confirmed:
            count = max(header, (confirmed-len(found))*min_row - len(pending))
        else:
            match = field.search(pending)
            if match:
                if match[1] not in (b'pq',b'visqol'):
                    return b''.join(found), total-sum(map(len,found))
                count = header
            else:
                count = header-len(pending)
                if count <= 0:
                    raise ValueError('Unknown component before the scalar value boundary')
        end = min(total,offset+count)
        pending += read_range(offset,end)
        offset = end


def validate(body, members):
    seen = set()
    counts = Counter()
    for line in body.splitlines():
        r = json.loads(line)
        k,a,c = slot = r['row_id'],r['arm'],r['component']
        if (set(r)!={'row_id','source_id','arm','component','plan_id','values'} or r['plan_id']!=PLAN
                or k not in members or r['source_id']!=members[k] or a not in ARMS or c not in ('pq','visqol')
                or set(r['values'])!={c} or not math.isfinite(r['values'][c]) or slot in seen):
            raise ValueError('Unexpected blend recovery scalar')
        seen.add(slot)
        counts[c] += 1
    if counts['pq']!=len(members)*len(ARMS):
        raise ValueError('Incomplete blend PQ grid')
    return counts


def main():
    import requests
    owner = REF.split('/')[0]
    guard(owner,REF)
    api = authenticate(owner)
    if api.kernels_status(REF).status.name not in ('ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'):
        return False
    lock, roster = cohort()
    members = {}
    for i in range(2,7):
        req = json.loads((OUT/'requests'/f'c4_v33_blend_m1_p{i:03d}_fast.json').read_text())
        assert req['split_lock_sha256']==lock and set(req['candidate_arms'])==ARMS|{'S','X'}
        for item in req['items']:
            k = item['row_id']
            assert k not in members and item['source_id']==roster[k]['source_id']
            members[k] = item['source_id']
    assert len(members)==140 and len(set(members.values()))==20
    # The pinned worker writes identifiers, component and its 64-character plan before values.
    prefixes = [dict(row_id=k,source_id=s,arm=a,component=c) for k,s in members.items()
                for a in ARMS for c in ('pq','visqol','clap')]
    header = max(len(json.dumps(p))-1 for p in prefixes)
    assert header < min(len(json.dumps(dict(p,plan_id=PLAN)))-1 for p in prefixes)
    min_row = min(len(json.dumps(dict(p,plan_id=PLAN,values={p['component']:0})))+1 for p in prefixes)
    score_url, log = None, ''
    for page in output_pages(api,REF):
        log += page.log or ''
        for entry in page.files:
            if entry.file_name=='batch_v34/scores.jsonl':
                score_url = entry.url
        if score_url and 'visqol' in log:
            break
    marks = re.findall(r'\bvisqol (\d+) rows 0 failures',log)
    if not score_url or not marks or 'pq 1400 rows 0 failures' not in log:
        raise ValueError('Missing logged PQ or ViSQOL checkpoint')
    confirmed = max(map(int,marks))
    with requests.Session() as session:
        def request_range(start,end):
            headers = {'Range':f'bytes={start}-{end-1}','Accept-Encoding':'identity'}
            with session.get(score_url,headers=headers,stream=True,timeout=(10,35)) as response:
                response.raise_for_status()
                span = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',response.headers.get('Content-Range',''))
                if (response.status_code!=206 or not span or tuple(map(int,span.groups()[:2]))!=(start,end-1)
                        or response.headers.get('Content-Encoding','identity')!='identity'):
                    raise ValueError('Storage did not return the requested byte range')
                data = response.content
                if len(data)!=end-start:
                    raise ValueError('Truncated scalar byte range')
                return data,int(span[3])
        def fetch(start,end):
            from live_capacity import read_only_retry
            try:
                return read_only_retry(lambda:request_range(start,end))
            except requests.RequestException as exc:
                status = getattr(getattr(exc,'response',None),'status_code',None)
                raise RuntimeError(f'Blend scalar range failed ({type(exc).__name__}, HTTP {status})') from None
        _, total = fetch(0,1)
        if TARGET.is_file() and TARGET.stat().st_size==total:
            counts = validate(TARGET.read_bytes(),members)
            print('Collected blend scalars already available',dict(counts),flush=True)
            return True
        def read_range(start,end):
            data,size = fetch(start,end)
            if size!=total:
                raise ValueError('Blend checkpoint changed during transport')
            return data
        body, remaining = scalar_prefix(read_range,total,confirmed,min_row,header)
    counts = validate(body,members)
    assert sum(counts.values())>=confirmed
    guard(owner,REF)
    TARGET.parent.mkdir(exist_ok=True)
    tmp = TARGET.with_suffix('.tmp')
    tmp.write_bytes(body)
    tmp.replace(TARGET)
    print('Recovered',dict(counts),'on',len(set(members.values())),'sources. Uncopied bytes',remaining,flush=True)
    return True


if __name__=='__main__':
    main()
