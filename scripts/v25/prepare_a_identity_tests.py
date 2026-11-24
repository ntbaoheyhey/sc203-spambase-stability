"""Package identity and immutable-alias acceptance fixtures for Kaggle CPU."""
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
    for name,path in [('a_score_identity.py','scripts/v25/a_score_identity.py'),
                      ('test_a_score_identity.py','tests/v25/test_a_score_identity.py')]:
        files[name]=Path(path).read_text()
    projection_path=Path('outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json')
    projection=json.loads(projection_path.read_text())
    pilot=unpack(Path('outputs/v25/jobs/a-score-pilot-r1/run.py'))
    files['real_identity_fixture.json']=json.dumps(dict(entries=pilot['spec']['entries'],projection=projection))
    for name,text in files.items():
        if name.endswith('.py'):ast.parse(text,filename=name)
    job='a-identity-tests-r2';owner='sirvesta128';ref=owner+'/sc203-v25-'+job
    spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source=re.sub(r'BLOB="[^"]+"',lambda _: 'BLOB="'+blob+'"',source,count=1)
    source=source.replace('test_a_chunk_stats','test_a_score_identity').replace('a-stats-tests','a-identity-tests')
    source=source.replace('A_STATS_TESTS','A_IDENTITY_TESTS').replace('ANALYSIS_FIXTURES','A_IDENTITY_FIXTURES')
    source=source.replace('A-statistics-fixtures','A-identity-fixtures').replace('A_statistics_tests','A_identity_tests')
    ast.parse(source)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
                  inputs=[dict(ref=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in
                          [projection_path,Path('outputs/v25/jobs/a-score-pilot-r1/run.py')]],
                  source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
                  script_sha256=hashlib.sha256(source.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
                  gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=300,attempt=1,
                  created_utc=datetime.now(timezone.utc).isoformat(),result_path='a-identity-tests/result.json',
                  collect_roots=['a-identity-tests'])
    for name,data in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(data,indent=2)+'\n')
    print(job,'PREPARED; eight fixtures including actual identity metadata; no local statistics')


if __name__=='__main__':
    main()
