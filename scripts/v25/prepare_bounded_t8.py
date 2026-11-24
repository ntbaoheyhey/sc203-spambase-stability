"""One CPU reference repair and one separate CPU batch check, no repeated science."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['reference','batch']);a=parser.parse_args()
    old=Path('outputs/v25/jobs/t0-score-r2');b=unpack(old/'run.py');spec=b['spec'];files=b['files'];files.pop('t0_score_worker.py')
    files['evaluate.py']=Path('src/v25/toolkit/evaluate.py').read_text()
    files['bounded_t8_worker.py']=Path('scripts/v25/bounded_t8_worker.py').read_text()
    source_job='t8-parity-r1' if a.phase=='reference' else 't8-reference-repair-r1'
    source=Path('outputs/v25/jobs')/source_job/'collected'/('t8' if a.phase=='reference' else 't8-repair')/'pinned.jsonl'
    m=json.loads(source.parents[2].joinpath('manifest.json').read_text())
    assert any(o['path']==str(source) and o['sha256']==sha(source) for o in m['outputs'])
    assert m['status']==('CANCEL_ACKNOWLEDGED' if a.phase=='reference' else 'COMPLETE')
    reference=[json.loads(line) for line in source.read_text().splitlines() if line]
    assert len(reference)==(48 if a.phase=='reference' else 50)
    job='t8-'+a.phase+'-repair-r1';ref='lquangnhtt/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    spec.update(job=job,kernel_ref=ref,phase=a.phase,items=spec['items'][:50],reference_rows=reference,reference_sha256=sha(source),
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(b['spec'])
    from bounded_t8_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=json.loads((old/'kernel-metadata.json').read_text());metadata.update(id=ref,title='SC203 v25 '+job,enable_gpu=False)
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(source),sha256=sha(source))],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200 if a.phase=='reference' else 7200,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='t8-repair/result.json',collect_roots=['t8-repair','runtime-lock.json'],
        collect_paths=['t8-repair/result.json','t8-repair/pinned.jsonl','t8-repair/parity.csv','t8-repair/fast.json','t8-repair/RUN_REGISTRY.csv','runtime-lock.json'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,phase=a.phase,n_reused=len(reference),gpu_hours=0)))


if __name__=='__main__':main()
