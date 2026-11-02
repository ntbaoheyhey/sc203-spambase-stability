"""Pinned public artifacts; selective downloads; never fetch all of RawStems."""
import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
import json
import random
import time
import requests
from .common import ROOT, STEMS, digest, write_json, write_jsonl

def fetch(url, dst):
    dst = Path(dst); dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.stat().st_size: return dst
    tmp = dst.with_name(dst.name + '.partial')
    for attempt in range(3):
        try:
            with requests.get(url, stream=True, timeout=(30, 120)) as r:
                r.raise_for_status()
                with tmp.open('wb') as f:
                    for b in r.iter_content(2**20): f.write(b)
            tmp.replace(dst); return dst
        except requests.RequestException:
            if attempt == 2: raise
            time.sleep(2**attempt)

def revision(repo, kind='model'):
    pin_file=ROOT/'configs/data_pins.json'
    pin_keys={'MSRChallenge/2025TestSet':'challenge_dataset_revision','yongyizang/MSRBench':'msrbench_dataset_revision'}
    if pin_file.exists() and repo in pin_keys:
        pinned=json.loads(pin_file.read_text()).get(pin_keys[repo])
        if pinned:return pinned
    r = requests.get('https://huggingface.co/api/' + ('datasets/' if kind=='dataset' else 'models/') + repo, timeout=60)
    r.raise_for_status(); return r.json()['sha']

def hf_url(repo, rev, filename, dataset=False):
    return 'https://huggingface.co/' + ('datasets/' if dataset else '') + repo + '/resolve/' + rev + '/' + quote(filename, safe='/')

def prepare_challenge(stems, per_stratum, seed, out):
    repo = 'MSRChallenge/2025TestSet'; rev = revision(repo, 'dataset')
    meta = fetch(hf_url(repo,rev,'metadata.jsonl',True), ROOT/'data/challenge'/rev/'metadata.jsonl')
    records = [json.loads(x) for x in meta.read_text().splitlines()]
    reverse = {v[0]: k for k,v in STEMS.items()}
    groups = defaultdict(list)
    for r in records:
        stem = reverse[r['instrument']]
        if r['has_target'] and stem in stems:
            groups[(stem, r['subset'])].append(r)
    selected = []
    for key, rows in sorted(groups.items()):
        rows.sort(key=lambda x:x['file_id'])
        random.Random(str(seed)+str(key)).shuffle(rows)
        selected.extend(rows if per_stratum == 0 else rows[:per_stratum])
    if not selected: raise ValueError('No paired examples selected')
    tasks = []
    for r in selected:
        for field in ['mixture_file_name','target_file_name']:
            tasks.append((hf_url(repo,rev,r[field],True),ROOT/'data/challenge'/rev/r[field]))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda t:fetch(*t),tasks))
    rows = []
    for r in selected:
        mix=ROOT/'data/challenge'/rev/r['mixture_file_name']; target=ROOT/'data/challenge'/rev/r['target_file_name']
        rows.append(dict(dataset=repo, revision=rev, split='test', clip_id=r['file_id'],
                         group_id=digest(target), group_basis='exact_encoded_target_sha256_not_verified_song',
                         stem=reverse[r['instrument']], condition=r['subset'],
                         augmentation=r.get('augmentation_type'), mixture=str(mix.relative_to(ROOT)),
                         target=str(target.relative_to(ROOT)), mixture_sha256=digest(mix), target_sha256=digest(target)))
    write_jsonl(out, rows)
    write_json(str(out)+'.selection.json',dict(seed=seed,per_stratum=per_stratum,stems=stems,
               rule='seeded random selection per instrument and paired subset, before inspecting scores',n=len(rows)))
    print(f'Saved {len(rows)} paired examples to {out}',flush=True)

def prepare_bench(stem, n, dts, seed, out):
    from remotezip import RemoteZip
    repo='yongyizang/MSRBench'; rev=revision(repo,'dataset')
    filename=STEMS[stem][0]+'.zip'; root=ROOT/'data/msrbench'/rev/STEMS[stem][0]
    url=hf_url(repo,rev,filename,True)
    rows=[]
    # RemoteZip performs HTTP range requests: only the selected FLAC members are transferred.
    with RemoteZip(url, timeout=120) as z:
        names=z.namelist()
        targets=sorted(p for p in names if '/target' in '/'+p and p.endswith('.flac'))
        random.Random(seed).shuffle(targets)
        for target_member in targets[:n]:
            clip=Path(target_member).stem
            target=root/target_member
            for dt in dts:
                matches=[p for p in names if p.endswith('/'+clip+f'_DT{dt}.flac') or p==clip+f'_DT{dt}.flac']
                if len(matches)!=1: raise ValueError(f'Cannot locate exactly one mixture for {clip} DT{dt}')
                member=matches[0]; mix=root/member
                for source,dst in [(target_member,target),(member,mix)]:
                    if not dst.exists():
                        dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(z.read(source))
                rows.append(dict(dataset=repo,revision=rev,split='validation',clip_id=clip+f'_DT{dt}',
                   group_id=clip,group_basis='MSRBench_source_clip_id_not_verified_song',stem=stem,condition=f'DT{dt}',
                   mixture=str(mix.relative_to(ROOT)),target=str(target.relative_to(ROOT)),
                   mixture_sha256=digest(mix),target_sha256=digest(target)))
    if not rows: raise ValueError('Archive had no matched paired audio')
    write_jsonl(out,rows);print(f'Saved {len(rows)} validation examples to {out}',flush=True)

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest='command',required=True)
    c=sub.add_parser('challenge'); c.add_argument('--stems',nargs='+',choices=list(STEMS),default=['vocals'])
    c.add_argument('--per-stratum',type=int,default=4,help='0 = all paired clips')
    c.add_argument('--seed',type=int,default=203);c.add_argument('--out',default='data/manifests/test.jsonl')
    b=sub.add_parser('bench');b.add_argument('--stem',choices=list(STEMS),default='vocals')
    b.add_argument('--n',type=int,default=8); b.add_argument('--dts',nargs='+',type=int,default=[0,4,6])
    b.add_argument('--seed',type=int,default=203);b.add_argument('--out',default='data/manifests/validation.jsonl')
    a=p.parse_args()
    if a.command=='challenge': prepare_challenge(a.stems,a.per_stratum,a.seed,a.out)
    else: prepare_bench(a.stem,a.n,a.dts,a.seed,a.out)
if __name__=='__main__': main()
