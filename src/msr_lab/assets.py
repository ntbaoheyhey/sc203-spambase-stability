import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from .common import ROOT,STEMS,UFORMER,digest,write_json
from .download import fetch,hf_url

def main():
    p=argparse.ArgumentParser();p.add_argument('--stems',nargs='+',choices=list(STEMS),default=list(STEMS))
    p.add_argument('--restoration',action='store_true');p.add_argument('--uformer',action='store_true')
    a=p.parse_args();pins=json.loads((ROOT/'configs/artifact_pins.json').read_text())
    names={n for stem in a.stems for n in STEMS[stem][1]}
    if a.restoration:names.update(['denoise','dereverb'])
    tasks=[('chenxie95/xlance-msr-ckpt',pins['xlance_checkpoint_revision'],n+'.pth',n+'.pth') for n in sorted(names)]
    if a.uformer:
        tasks += [('yongyizang/MSR_UFormers',pins['uformer_checkpoint_revision'],'checkpoints/'+UFORMER[s]+'.pth','uformer_'+UFORMER[s]+'.pth') for s in a.stems if s in UFORMER]
    def get(t):
        repo,rev,remote,local=t;path=fetch(hf_url(repo,rev,remote),ROOT/'checkpoints'/local)
        print('Ready',local,flush=True)
        return dict(repo=repo,revision=rev,file=remote,local=local,bytes=path.stat().st_size,sha256=digest(path))
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=list(pool.map(get,tasks))
    write_json(ROOT/'checkpoints/manifest.json',rows)
if __name__=='__main__':main()
