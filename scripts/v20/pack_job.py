"""Portable immutable code bundles for private Kaggle jobs."""
import base64
import hashlib
import json
from pathlib import Path
import zlib

BASE=Path('outputs/v16_20261108T162135Z/v20b')
def pack(name,account,files,entry,spec,*,gpu=False,timeout=3600,datasets=(),kernels=()):
    for relative,path in files.items():
        if relative.endswith('.py'): compile(Path(path).read_text(),relative,'exec')
    compile(entry,'entry','exec')
    folder=BASE/name;folder.mkdir(exist_ok=False)
    payload=dict(files={name:Path(path).read_text() for name,path in files.items()},spec=spec)
    encoded=base64.b64encode(zlib.compress(json.dumps(payload).encode())).decode()
    script=folder/'run.py'
    script.write_text('import base64,json,zlib,sys\nfrom pathlib import Path\n'+
        'bundle=json.loads(zlib.decompress(base64.b64decode('+repr(encoded)+')))\n'+
        'for name,source in bundle["files"].items():\n p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)\n'+
        'sys.path.insert(0,str(Path.cwd()))\n'+entry+'\n')
    compile(script.read_text(),str(script),'exec')
    ref=account+'/sc203-v20-'+name+'-20261110'
    meta=dict(account=account,ref=ref,title='SC203 v20 '+name.replace('-',' ')+' 20261110',script=str(script),script_sha256=hashlib.sha256(script.read_bytes()).hexdigest(),gpu=gpu,timeout_s=timeout,datasets=list(datasets),kernels=list(kernels),payload_sha256=hashlib.sha256(json.dumps(payload).encode()).hexdigest())
    (folder/'spec.json').write_text(json.dumps(meta,indent=2)+'\n')
    (folder/'inputs.json').write_text(json.dumps(spec,indent=2)+'\n')
    return folder

if __name__=='__main__':
    dev=json.loads((BASE/'data/dev.json').read_text());test=json.loads((BASE/'data/fresh-test.json').read_text())
    sources=sorted({r['source_id'] for r in test['rows']},key=lambda s:hashlib.sha256(('20261110:'+s).encode()).hexdigest())
    for i,account in enumerate(('aajayagh','lquangnhtt')):
        chosen=set(sources[i::2]);role='dev-'+str(i+1)
        rows=[r for r in dev['rows'] if r['role']==role]+[r for r in test['rows'] if r['source_id'] in chosen]
        assert len(rows)==518
        print(pack('inputs-'+str(i+1),account,{'prefetch_worker.py':'scripts/v20/prefetch_worker.py'},'from prefetch_worker import main\nmain(bundle["spec"])',dict(rows=rows,dataset_revision=dev['dataset_revision']),timeout=10800))
