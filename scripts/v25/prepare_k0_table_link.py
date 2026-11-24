"""Extract existing small scorer records, then aggregate only on Kaggle CPU."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    index=Path('outputs/v25/provenance/k0/scorers/index.json')
    records=json.loads(index.read_text())['records']; tables=[]
    for record in records:
        for pin in record['outputs']:
            path=Path(pin['path'])
            if path.name not in ['per_sample.json','pq_records.jsonl']: continue
            raw=path.read_bytes(); assert hashlib.sha256(raw).hexdigest()==pin.get('stored_sha256',pin['sha256'])
            if path.suffix=='.jsonl':
                rows=[dict(sample_id=r['sample_id'],values={'PQ':r['scores']['PQ']})
                    for r in map(json.loads,raw.decode().splitlines()) if r['branch']=='sonicmaster']
            else:
                rows=[dict(sample_id=r['sample_id'],values={k:v for k,v in r['values']['sonicmaster'].items()
                    if k in ['ssim','kl_x1000','clip']}) for r in json.loads(raw)['rows']]
            tables.append(dict(ref=record['ref'],source_sha256=pin.get('stored_sha256',pin['sha256']),rows=rows))
    job='k0-table-link-r1'; ref='sirvesta128/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    worker=Path('scripts/v25/k0_table_link_worker.py').read_text();ast.parse(worker)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=dict(tables=tables,n_scorers=len(records)))).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('k0_table_link_worker.py').write_text(b['worker'])
    sys.path.insert(0,str(Path.cwd()))
    from k0_table_link_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account='sirvesta128',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(index),sha256=hashlib.sha256(index.read_bytes()).hexdigest())],
        source_hashes={'k0_table_link_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=900,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='table-link/result.json',collect_roots=['table-link'])
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,tables=len(tables),script_bytes=len(code))))


if __name__=='__main__':main()
