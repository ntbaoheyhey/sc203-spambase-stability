"""Package explicit partial-ASR registry acceptance on Kaggle."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    paths={'registry.py':'src/v25/toolkit/registry.py','runlog.py':'src/v25/engine/runlog.py','test_registry.py':'tests/v25/test_registry.py'}
    files={n:Path(p).read_text() for n,p in paths.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    job='t7-registry-checkpoint-r1';owner='cementtttt';ref=owner+'/sc203-v25-'+job
    source=Path('outputs/v25/jobs/t7-registry-shards-r2/run.py').read_text()
    begin=source.index('BLOB="')+6;end=source.index('"',begin)
    blob=base64.b64encode(zlib.compress(json.dumps(files).encode(),9)).decode()
    source=source[:begin]+blob+source[end:];ast.parse(source)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in paths.values()],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(source.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='registry-tests/result.json',collect_roots=['registry-tests'])
    for name,row in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(job,'PREPARED, four acceptance fixtures; no local execution')


if __name__=='__main__':main()
