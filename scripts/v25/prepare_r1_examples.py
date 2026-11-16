"""Lock six metadata examples and a Kaggle-only plotting package."""
import ast
import base64
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    sample=Path('outputs/v25/sample_192.csv')
    with sample.open() as f:rows=list(csv.DictReader(f))
    items=[]
    for i,group in enumerate(sorted({r['input_group'] for r in rows})):
        cls='vocal' if i%2==0 else 'no_vocal'
        ranked=sorted([r for r in rows if r['input_group']==group and r['vocal_class']==cls],
            key=lambda r:hashlib.sha256(('20261116:R1:'+r['source_id']).encode()).hexdigest())
        items.append({k:ranked[0][k] for k in ['sample_id','source_id','input_group','vocal_class','cell']})
    assert len(items)==6
    selection=Path('outputs/v25/cohorts/r1_examples6.json')
    body=dict(items=items,sample_sha256=sha(sample),rule='sorted input groups; alternating vocal/no_vocal; seed20261116:R1 SHA rank',quality_numbers_read=0)
    if selection.exists():assert json.loads(selection.read_text())==body
    else:selection.write_text(json.dumps(body,indent=2)+'\n')
    w1=Path('outputs/v25/jobs/w1-audio-aajayagh-r2/collected/w1-audio/result.json')
    parent=json.loads(w1.parents[2].joinpath('manifest.json').read_text())
    assert parent['status']=='COMPLETE' and any(o['path']==str(w1) and o['sha256']==sha(w1) for o in parent['outputs'])
    job='r1-examples-r1';account='aajayagh';ref=account+'/sc203-v25-'+job
    files={n:Path(p).read_text() for n,p in {'r1_examples_worker.py':'scripts/v25/r1_examples_worker.py','runlog.py':'src/v25/engine/runlog.py'}.items()}
    for n,s in files.items():ast.parse(s,filename=n)
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        items=items,w1_sha256=sha(w1),selection_sha256=sha(selection),source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from r1_examples_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[parent['kernel_ref']])
    m=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [w1,selection,Path('docs/v25/learn/R1.md')]],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='r1-examples/result.json',collect_roots=['r1-examples'],
        collect_extra_paths=['r1-examples/'+r['sample_id']+'.png' for r in items])
    for n,v in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(job,[r['sample_id'] for r in items])


if __name__=='__main__':main()
