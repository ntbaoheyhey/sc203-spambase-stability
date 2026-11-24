"""Package new K6 input/self arms only after the verified oracle gate opens."""
import ast,base64,hashlib,json,re,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts/k6_train64.json');cohort=json.loads(cp.read_text())
    gate,gm,gr=verified('v26-k6-aggregate-oracle-pilot-r1','pilot-aggregate/result.json')
    assert gr['status']=='COMPLETE_FRESH_PILOT_AGGREGATE' and gr['item']=='k6' and gr['n_sources']==16
    assert gr['cohort_sha256']==sha(cp) and gr['next_action']=='RUN_INPUT_SELF_REF_PILOT'
    fixture,fm,fr=verified('v26-k6-reference-tests-r1','reference-tests/result.json')
    assert fr['all_pass'] and fr['tests']==8
    for name,path in [('pilot_contract.py','scripts/v26/pilot_contract.py'),('reference_contract.py','scripts/v26/reference_contract.py'),('test_reference_decision.py','tests/v26/test_reference_decision.py')]:assert sha(path)==fm['source_hashes'][name]
    op,om,oracle=verified('v26-k6-inference-oracle-pilot-r1','k6-oracle/result.json')
    sp,sm,stage=verified('v26-k6-stage-pilot-r1','fresh-stage/result.json')
    rp,rm,runtime=verified('k0-stage-aajayagh-r1','k0-stage/result.json')
    assert oracle['cohort_sha256']==stage['cohort_sha256']==sha(cp)
    assert oracle['source_ids']==cohort['pilot_source_ids'] and oracle['n_sources']==16
    assert len(oracle['identity_checks'])==2 and all(r['all_pass'] for r in oracle['identity_checks'])
    assert gm['account']==om['account']==sm['account']==rm['account']=='aajayagh'
    origin=Path('outputs/v25/jobs/v26-k6-inference-oracle-pilot-r1/run.py');old=unpack(origin)
    files={n:s for n,s in old['files'].items() if n!='k6_oracle_worker.py'}
    assert files['k6_reference.py']==Path('scripts/v26/k6_reference.py').read_text()
    assert files['core.py']==Path('src/v25/engine/core.py').read_text()
    files['k6_deployable_worker.py']=Path('scripts/v26/k6_deployable_worker.py').read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    job='v26-k6-inference-deployable-pilot-r1';ref='aajayagh/sc203-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(old['spec'],job=job,kernel_ref=ref,code_commit=commit,phase='deployable-pilot',
        oracle_sha256=sha(op),oracle_gate_sha256=sha(gate),oracle_next_action=gr['next_action'])
    assert spec['stage_sha256']==sha(sp) and spec['runtime_sha256']==sha(rp) and spec['cohort_sha256']==sha(cp)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=re.sub(r'BLOB="[^"]+"','BLOB="'+blob+'"',origin.read_text()).replace('from k6_oracle_worker import main','from k6_deployable_worker import main')
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    inputs=[cp,gate,fixture,op,sp,rp,Path('docs/v26/prereg/K6.md'),Path('docs/v26/prereg/K6_DEPLOYABLE_IMPLEMENTATION.md')]
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=[sm['kernel_ref'],rm['kernel_ref'],om['kernel_ref']])
    manifest=dict(account='aajayagh',kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='k6-deployable/result.json',
        collect_roots=['k6-deployable','runtime-lock.json'],source_ids=cohort['pilot_source_ids'],phase='deployable-pilot',runtime_assets_only=True)
    for name,row in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/name).write_text(json.dumps(row,indent=2)+'\n')
    print(json.dumps(dict(job=job,source_count=16,new_arms_per_source=4,submitted=False)))


if __name__=='__main__':main()
