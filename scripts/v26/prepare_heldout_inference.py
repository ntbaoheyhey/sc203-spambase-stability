"""Reuse exact pilot adapters to package the selected arm on a new source block."""
import argparse,ast,base64,hashlib,json,re,subprocess,sys,zlib
from datetime import datetime,timezone
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from heldout_plan import scale_plan


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('item',choices=['k2','k3','k5','k6']);parser.add_argument('part',type=int,choices=range(3));args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts')/(args.item+'_train64.json');cohort=json.loads(cp.read_text())
    assert subprocess.check_output(['git','show','HEAD:'+str(cp)])==cp.read_bytes()
    phase='deployable-pilot' if args.item=='k6' else 'pilot'
    gate_root='boundary-aggregate' if args.item in ['k2','k3'] else 'pilot-aggregate'
    gp,gm,gr=verified(f'v26-{args.item}-aggregate-{phase}-r1',gate_root+'/result.json')
    assert gr['cohort_sha256']==sha(cp);plan=scale_plan(cohort,gr,args.part)
    fp,fm,fr=verified('v26-heldout-scale-tests-r1','heldout-tests/result.json')
    assert fr['all_pass'] and fr['tests']==8
    assert sha('scripts/v26/heldout_plan.py')==fm['source_hashes']['heldout_plan.py']
    sp,sm,sr=verified(f'v26-{args.item}-stage-scale-p{args.part}-r1','fresh-stage/result.json')
    assert sr['phase']=='scale' and sr['scale_part']==args.part and sr['pilot_gate_sha256']==sha(gp)
    assert sr['cohort_sha256']==sha(cp) and [r['source_id'] for r in sr['rows']]==plan['source_ids']
    owner='lquangnhtt' if args.item=='k5' else 'aajayagh'
    root={'k2':'boundary-inference','k3':'boundary-inference','k5':'schedule-inference','k6':'k6-deployable'}[args.item]
    pilot=f'v26-{args.item}-inference-{phase}-r1'
    ip,im,ir=verified(pilot,root+'/result.json')
    assert ir['cohort_sha256']==sha(cp) and ir['n_sources']==16
    assert len(ir['identity_checks'])==2 and all(r['all_pass'] for r in ir['identity_checks'])
    rp,rm,rr=verified('k0-stage-'+owner+'-r1','k0-stage/result.json')
    assert sm['account']==im['account']==gm['account']==rm['account']==owner
    for m in [sm,im,fm]:
        for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
    origin=Path('outputs/v25/jobs')/pilot/'run.py';prior=unpack(origin)
    old_worker={'k2':'boundary_inference_worker','k3':'boundary_inference_worker','k5':'schedule_inference_worker','k6':'k6_deployable_worker'}[args.item]
    files={n:s for n,s in prior['files'].items() if n!=old_worker+'.py'}
    # Source comparison is metadata only. Never update a model/adapter silently at scale.
    assert files['core.py']==Path('src/v25/engine/core.py').read_text()
    adapter={'k2':'boundary_adapters.py','k3':'boundary_adapters.py','k5':'schedule_adapter.py','k6':'k6_reference.py'}[args.item]
    assert files[adapter]==Path('scripts/v26',adapter).read_text()
    for n in ['heldout_plan.py','heldout_scale_worker.py']:files[n]=Path('scripts/v26',n).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    job=f'v26-{args.item}-inference-scale-p{args.part}-r1';ref=owner+'/sc203-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(prior['spec'],job=job,kernel_ref=ref,code_commit=commit,phase='scale',scale_part=args.part,
        cohort=cohort,source_ids=plan['source_ids'],plan=plan,pilot_gate=gr,pilot_gate_sha256=sha(gp),
        stage_sha256=sha(sp),runtime_sha256=sha(rp),cohort_sha256=sha(cp))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=re.sub(r'BLOB="[^"]+"','BLOB="'+blob+'"',origin.read_text()).replace('from '+old_worker+' import main','from heldout_scale_worker import main')
    assert 'from heldout_scale_worker import main' in code;ast.parse(code);assert len(code.encode())<1_000_000
    inputs=[cp,gp,fp,sp,ip,rp,Path('docs/v26/prereg')/(args.item.upper()+'.md'),Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md')]
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=[sm['kernel_ref'],rm['kernel_ref']])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=3600,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='heldout-inference/result.json',
        collect_roots=['heldout-inference','runtime-lock.json'],source_ids=plan['source_ids'],phase='scale',runtime_assets_only=True)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    for n,obj in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(obj,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=16,arms=plan['arms'],submitted=False)))


if __name__=='__main__':main()
