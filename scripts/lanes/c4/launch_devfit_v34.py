"""Prepare or run a private DEV_FIT32 render using the C4 lease and Kaggle limits."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from dispatch_io import exact_ref_before_submit, read_json, write_json
from guards import ROOT, c4_guard, check_local, job_folder
from job_c4 import IMAGE
from kaggle_access import authenticate, quota
from live_capacity_c4 import live_capacity
from package_c4 import build_source, unpack

OUT = Path('outputs/lanes/c4')
BASE = OUT/'inputs/v33'
SCRIPTS = Path('scripts/lanes/c4')
TRAIN = OUT/'jobs/c4-v33-dft0-e3-r1'
WAVE = 'vanthinhh/sc203-c3-v33-stage-fit-r3'
LATENT = 'cementtttt/sc203-c3-v33-latent-fit-p001-r2'
C3_RELEASE = 'a99d3003627b1c4c4ebfed32b5bed1f661c405bc'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def segments(first):
    parts = []
    for i in range(first, 9):
        manifest = BASE/f'devfit_p{i:03}.json'
        data = read_json(manifest)
        if data['split'] != 'DEV_FIT' or data['official_split'] != 'train':
            raise ValueError('Expected DEV_FIT within SonicMaster TRAIN')
        rows = data['rows']
        ids = [r['pair_id'] for r in rows]
        sources = [r['source_id'] for r in rows]
        if len(ids) != 28 or len(set(sources)) != 4 or any(sources.count(s) != 7 for s in set(sources)):
            raise ValueError('Expected four complete sources per shard')
        parts.append(dict(index=i, start=(i-1)*28, manifest=str(manifest), ids=ids, sources=sources))
    members = [json.loads(line)['row_id'] for line in (BASE/'devfit_membership.jsonl').read_text().splitlines()]
    if [pair for p in parts for pair in p['ids']] != members[(first-1)*28:224]:
        raise ValueError('Source order outside the canonical DEV_FIT panel')
    return parts


def release_hash(ref, bundle):
    slug = ref.split('/sc203-')[1]
    path = f'outputs/lanes/c3/jobs/{slug}/collected/{bundle}/result.json'
    return sha(subprocess.check_output(['git','show',C3_RELEASE+':'+path]))


def decoder(spec, files):
    train = read_json(BASE/'dft0_e3_delivery.json')
    renderer = read_json(BASE/'dft0_e3_renderer_delivery.json')
    parent = read_json(TRAIN/'manifest.json')
    result = read_json(TRAIN/'collected'/parent['result_path'])
    model = result['train_result']
    if not (result['training_complete'] and model['no_x'] and model['step']==2000
            and model['sources']==147 and model['latent_source']=='sonic'):
        raise ValueError('Expected the complete 2,000-step no-X checkpoint on 147 sources')
    files.update({p:s for p,s in renderer['files'].items() if p.startswith('iad/')})
    files['k0_wheel_runtime.py'] = train['intake']['transport_sources']['scripts/lanes/c2/k0_wheel_runtime.py']
    for name in ('bind_latent_release.py','C3_TRAIN_manifest.json'):
        files[name] = train['intake']['c2_files'][name]
    files['DEV_FIT_rows.jsonl'] = (BASE/'devfit_membership.jsonl').read_text()
    native = renderer['native_inputs']
    latents = [(native['latent_source']['ref'],native['latent_result_sha256']),
               (LATENT,release_hash(LATENT,'c3-v33-latents'))]
    for part in spec['parts']:
        part['latent_ref'],part['latent_sha'] = latents[int(part['index']>1)]
    spec.update(runtime=train['dft0_spec']['runtime'], training_data=train['c2_spec']['c3_data'],
                render_commit=renderer['c2_code_commit'], contract_sha=native['latent_contract_sha256'],
                split_sha=renderer['split_lock_sha256'], membership_sha=renderer['membership_sha256'],
                wave_ref=WAVE, wave_sha=release_hash(WAVE,'c3-v33-waveforms'),
                checkpoint_path=train['dft0_spec']['output_name']+'/latest.pt',
                checkpoint_sha=model['checkpoint_sha256'])
    return [*train['kernel_sources'],parent['kernel_ref'],WAVE,*(r for r,_ in latents)]


def focus_parts():
    parts = []
    all_rows = []
    for segment in segments(1):
        bundle = read_json(BASE/f"devfit_p{segment['index']:03}_references.json")
        for row in bundle['items']:
            if len(row['types'])==1 and row['types'][0] in {'dark','xband'} and not row['hidden_clipping'][0]:
                all_rows.append(dict(row_id=row['row_id'],source_id=row['source_id'],
                                     X=row['arms']['X'],S=row['arms']['S']))
    if len(all_rows)!=17 or len({r['source_id'] for r in all_rows})!=16:
        raise ValueError('Expected the locked single dark/xband mask')
    for i in range(0,len(all_rows),4):
        rows=all_rows[i:i+4]
        parts.append(dict(index=1+i//4,inputs=rows,ids=[r['row_id'] for r in rows],
                          sources=[r['source_id'] for r in rows]))
    return parts


def resume_render(previous, arm, parts, ref):
    folder=job_folder(ROOT,previous.parents[2])
    parent=read_json(folder/'manifest.json')
    if previous!=folder/'collected'/parent['result_path'] or parent['authority']['arm']!=arm:
        raise ValueError('Resume requires the original C4 job result')
    result=read_json(previous)
    path=folder/'run.py'
    if sha(path.read_bytes())!=parent['script_sha256']:
        raise ValueError('Original executable differs from the submitted job')
    payload=unpack(path)
    spec=payload['spec']
    done=result['completed']
    planned=[(p['output'],p['ids'],p['sources']) for p in parts]
    if (result['status']!='PARTIAL_CHECKPOINT' or result['all_pass'] or not done
            or result['kernel_ref']!=parent['kernel_ref'] or result['arm']!=arm
            or result['config_sha']!=spec['config_sha']
            or planned!=[(p['output'],p['ids'],p['sources']) for p in spec['parts']]
            or done!=[n for n,_,_ in planned[:len(done)]] or len(done)>=len(parts)):
        raise ValueError('Partial source groups or frozen experiment differ')
    pairs=[(i,s) for _,ids,sources in planned[:len(done)] for i,s in zip(ids,sources)]
    if [(r['row_id'],r['source_id']) for r in result['rows']]!=pairs:
        raise ValueError('Partial result has missing or reordered native waveform rows')
    # Resume using the actual original worker, even after unrelated launcher edits.
    spec.update(kernel_ref=ref,previous={k:result[k] for k in ('arm','config_sha','completed','rows')})
    meta=read_json(folder/'kernel-metadata.json')
    return spec,payload['files'],meta['kernel_sources'],parent['code_commit']


def prepare(arm, owner, attempt, previous):
    first = 2 if arm=='POST' else 1
    label = {'DFT0':'dft0-fit32','POST':'post-fit28','FOCUS':'deepafx-eq16','MIDPOINTS':'blend-mid32'}[arm]
    job = f'c4-v34-{label}-r{attempt}'
    ref = owner+'/sc203-'+job
    c4_guard(owner,ref)
    folder = OUT/'jobs'/job
    if folder.exists():
        raise FileExistsError('Existing job folder; use submit to reconcile it')
    parts = focus_parts() if arm=='FOCUS' else segments(first)
    spec = dict(arm=arm, parts=parts, timeout_s=1800 if arm=='FOCUS' else 3600, part_margin_s=660)
    files = {}
    for part in spec['parts']:
        part['output'] = f"c4-v34-{arm.lower()}-p{part['index']:03}"
    entrypoint='devfit_render_v34'
    if arm=='MIDPOINTS':
        entrypoint='blend_midpoints_v34'
        spec['hundredths']=[5,15,25,35,45]
        first_native=read_json(BASE/'dft0_e3_renderer_delivery.json')['native_inputs']
        expanded=release_hash(LATENT,'c3-v33-latents')
        for part in parts:
            part['latent_sha']=first_native['latent_result_sha256'] if part['index']==1 else expanded
            files[part['manifest']]=Path(part['manifest']).read_text()
        mounts=[first_native['latent_source']['ref'],LATENT]
    elif arm=='DFT0':
        mounts=decoder(spec,files)
    elif arm=='FOCUS':
        path=SCRIPTS/'strong_focus_v34.py'
        files[str(path)]=path.read_text()
        mounts=['vanthinhh/sc203-c3-v33-latent-fit4-r1',LATENT]
    else:
        previous_post=OUT/'jobs/c4-v33-post-p001-r1'
        files.update(unpack(previous_post/'run.py')['files'])
        name=str(SCRIPTS/'v33_post_worker.py')
        files[name]=Path(name).read_text()
        for part in spec['parts']:
            files[part['manifest']]=Path(part['manifest']).read_text()
        mounts=[LATENT,'hoangan269/sc203-c4-apollo-smoke-r2']
    for name in (entrypoint+'.py','sonicmaster_cli_worker.py'):
        path=SCRIPTS/name
        files[str(path)]=path.read_text()
    spec['source_hashes']={p:sha(body.encode()) for p,body in files.items()}
    spec['config_sha']=sha(json.dumps(spec,sort_keys=True).encode())
    spec['kernel_ref']=ref
    revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    if previous:
        if arm=='MIDPOINTS':
            raise ValueError('CPU midpoint run has no GPU source-group checkpoint')
        spec,files,mounts,revision=resume_render(previous,arm,parts,ref)
    script=build_source(files,spec,entrypoint)
    meta=dict(id=ref,title=ref.split('/')[1],code_file='run.py',language='python',kernel_type='script',
              is_private=True,enable_gpu=(arm!='MIDPOINTS'),enable_internet=(arm=='FOCUS'),kernel_sources=mounts,dataset_sources=[])
    record=dict(account=owner,kernel_ref=ref,code_commit=revision,script_sha256=sha(script.encode()),
                status='PREPARED',start_utc=None,end_utc=None,timeout_s=spec['timeout_s'],
                result_path='c4-v34/result.json',collect_paths=['c4-v34/result.json'],
                collect_roots=['c4-v34'],study='C4',authority=dict(phase='v34-dev-fit',arm=arm,split='DEV_FIT'),
                claim_id={'DFT0':'H0','POST':'B1','FOCUS':'B2','MIDPOINTS':'H-B'}[arm],
                n_sources=len({s for part in parts for s in part['sources']}))
    staging=Path(tempfile.mkdtemp(dir=Path('.qa/c4'),prefix=job+'-'))
    (staging/'run.py').write_text(script)
    write_json(staging/'kernel-metadata.json',meta)
    write_json(staging/'manifest.json',record)
    staging.rename(folder)
    print(ref,record['n_sources'],'sources',len(script),'bytes')


def submit(folder):
    folder=job_folder(ROOT,folder)
    path=folder/'manifest.json'
    m=read_json(path)
    owner,ref=m['account'],m['kernel_ref']
    c4_guard(owner,ref)
    meta=read_json(folder/'kernel-metadata.json')
    frozen_blend = m['authority'].get('phase') in ('v35-ext-blend', 'v35-val-blend')
    if frozen_blend:
        from ext_blend_job_v35 import validate_job, verify_mounts
        validate_job(folder, m, meta)
    elif (m['authority'].get('phase') not in ('v34-dev-fit','v35-d3') or m['authority']['split']!='DEV_FIT'
            or (m['authority']['phase']=='v35-d3' and m['authority']['arm']!='D3')
            or not meta['is_private'] or meta['id']!=ref):
        raise ValueError('Expected a private C4 DEV_FIT package')
    source=(folder/'run.py').read_text()
    if sha(source.encode())!=m['script_sha256']:
        raise ValueError('Packaged code changed')
    api=authenticate(owner)
    # Serialize checks and saves per owner, even if a wake arrives concurrently.
    with (Path('.qa/c4')/(owner+'-submit.lock')).open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        m=read_json(path)
        existing,_=exact_ref_before_submit(owner,ref)
        if existing is not None:
            from account_pool_c4 import metadata
            remote=metadata(api,'kernel',ref)
            if not remote['private'] or remote['source_sha256']!=m['script_sha256']:
                raise ValueError('Existing reference has different code or visibility')
            m.update(status=existing,version=remote['version'],kernel_id=remote['id'])
            write_json(path,m)
            print(ref,existing,'already exists')
            return
        if m['status']!='PREPARED':
            raise ValueError('Prior submission intent or terminal outcome; reconcile before submitting')
        active=live_capacity(owner,api)
        available=quota(api)['available_hours']
        print(ref,'GPU sessions',active['gpu'],'CPU sessions',active['cpu'],'quota hours',available,flush=True)
        gpu=meta['enable_gpu']
        if (active['gpu' if gpu else 'cpu'] >= (2 if gpu else 5) or
                (gpu and m['timeout_s']>available*3600)):
            raise RuntimeError('Kaggle session limit or insufficient session time')
        check_local(ROOT)
        c4_guard(owner,ref)
        if frozen_blend:
            verify_mounts(api, m['source_versions'])
        from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
        request=ApiSaveKernelRequest()
        request.slug,request.new_title=ref,meta['title']
        request.text,request.language,request.kernel_type=source,'python','script'
        request.is_private,request.enable_gpu,request.enable_internet=True,gpu,meta['enable_internet']
        if gpu:
            request.machine_shape='NvidiaTeslaT4'
        request.docker_image,request.docker_image_pinning_type=IMAGE,'original'
        request.kernel_data_sources=meta['kernel_sources']
        request.dataset_data_sources=meta['dataset_sources']
        request.session_timeout_seconds=m['timeout_s']
        m.update(status='SUBMITTING',start_utc=datetime.now(timezone.utc).isoformat())
        write_json(path,m)
        with api.build_kaggle_client() as client:
            response=client.kernels.kernels_api_client.save_kernel(request)
        if response.error or response.invalid_kernel_sources or response.invalid_dataset_sources:
            m.update(status='SUBMISSION_REJECTED',failure_cause=str(response.error),
                     invalid_kernel_sources=list(response.invalid_kernel_sources))
        elif (response.ref or ref).removeprefix('/code/')==ref:
            m.update(status='SUBMITTED',version=response.version_number,kernel_id=response.kernel_id)
        else:
            raise RuntimeError('Unexpected saved reference; reconcile before any retry')
        write_json(path,m)
        print(ref,m['status'],m.get('invalid_kernel_sources',[]),flush=True)
        if m['status']=='SUBMISSION_REJECTED':
            raise RuntimeError('Kaggle rejected this private experiment')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    make=sub.add_parser('prepare')
    make.add_argument('arm',choices=['DFT0','POST','FOCUS','MIDPOINTS'])
    make.add_argument('owner')
    make.add_argument('--attempt',type=int,default=1)
    make.add_argument('--previous',type=Path)
    send=sub.add_parser('submit')
    send.add_argument('folder',type=Path)
    args=parser.parse_args()
    check_local(ROOT)
    if args.action=='prepare':
        prepare(args.arm,args.owner,args.attempt,args.previous)
    else:
        try:
            submit(args.folder)
        except Exception as error:
            print('Submit error',type(error).__name__,getattr(getattr(error,'response',None),'status_code',None),
                  str(error) if isinstance(error,(ValueError, RuntimeError)) else '',file=sys.stderr)
            sys.exit(1)
