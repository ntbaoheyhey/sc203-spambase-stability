"""Package the locked ten W2/W4 acceptance fixtures on Kaggle CPU."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib
from prepare_t0 import unpack


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    source=Path('outputs/v25/jobs/a-stats-tests-r1/run.py').read_text()
    old=unpack(Path('outputs/v25/jobs/a-stats-tests-r1/run.py'))
    files={'runlog.py':old['files']['runlog.py']}
    for name,path in [('w2_w4_stats.py','scripts/v25/w2_w4_stats.py'),
                      ('test_w2_w4_stats.py','tests/v25/test_w2_w4_stats.py')]:
        files[name]=Path(path).read_text()
    for name,text in files.items():
        ast.parse(text,filename=name)
    job='w2-w4-tests-r1';owner='sirvesta128';ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=re.sub(r'BLOB="[^"]+"',lambda _: 'BLOB="'+blob+'"',source,count=1)
    for a,b in [('test_a_chunk_stats','test_w2_w4_stats'),('a-stats-tests','w2-w4-tests'),
                ('A_STATS_TESTS','W2_W4_TESTS'),('ANALYSIS_FIXTURES','W2_W4_FIXTURES'),
                ('A-statistics-fixtures','W2-W4-fixtures'),('A_statistics_tests','W2_W4_tests')]:
        source=source.replace(a,b)
    ast.parse(source)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],inputs=[],
                  source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
                  script_sha256=hashlib.sha256(source.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
                  gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=300,attempt=1,
                  created_utc=datetime.now(timezone.utc).isoformat(),result_path='w2-w4-tests/result.json',
                  collect_roots=['w2-w4-tests'])
    for name,data in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(data,indent=2)+'\n')
    print(job,'PREPARED; ten fixtures; no local statistics')


if __name__=='__main__':
    main()
