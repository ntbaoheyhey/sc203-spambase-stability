"""Bind OFAT acceptance fixtures to the already verified analysis primitives."""
import ast,base64,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import sha,verified


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof,pm,r=verified('a-stats-tests-r1','a-stats-tests/result.json')
    assert r['all_pass'] and r['tests']==6
    proof2,pm2,r2=verified('a-importance-tests-r1','importance-tests/result.json')
    assert r2['all_pass'] and r2['tests']==7
    old=unpack(Path('outputs/v25/jobs/a-stats-tests-r1/run.py'))
    files={n:old['files'][n] for n in ['a_chunk_stats.py','pinned_fad.py','method_v25i_stats.py','runlog.py']}
    for n in ['a_ofat_stats.py','a_importance_stats.py']:
        files[n]=Path('scripts/v25',n).read_text()
    files['test_a_ofat.py']=Path('tests/v25/test_a_ofat.py').read_text()
    assert hashlib.sha256(files['a_importance_stats.py'].encode()).hexdigest()==pm2['source_hashes']['a_importance_stats.py']
    for n,s in files.items():ast.parse(s,filename=n)
    job='a-ofat-tests-r1';account='cementtttt';ref=account+'/sc203-v25-'+job
    spec=dict(job=job,account=account,kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    code=Path('outputs/v25/jobs/a-stats-tests-r1/run.py').read_text()
    begin=code.index('BLOB="')+6;end=code.index('"',begin)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=code[:begin]+blob+code[end:]
    code=code.replace('test_a_chunk_stats','test_a_ofat').replace('a-stats-tests','a-ofat-tests').replace('A_STATS_TESTS','A_OFAT_TESTS')
    ast.parse(code)
    folder=Path('outputs/v25/jobs')/job
    if folder.exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    folder.mkdir(exist_ok=True);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),inputs=[dict(ref=str(q),sha256=sha(q)) for q in [proof,proof2]],
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='a-ofat-tests/result.json',collect_roots=['a-ofat-tests'])
    for n,r in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/n).write_text(json.dumps(r,indent=2)+'\n')
    print(job,'PREPARED; eight OFAT integration fixtures; Kaggle only')


if __name__=='__main__':main()
