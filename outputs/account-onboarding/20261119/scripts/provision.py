"""Onboard the nine explicitly supplied accounts using private shared inputs."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
import sys
sys.path[:0]=['scripts/v25','scripts/v24']
from account_pool import grant_inputs,metadata
from kaggle_access import authenticate,quota,output_pages
from dispatch_io import read_json,write_json

BASE=Path('outputs/account-onboarding/20261119')
DATASETS=[
 'aajayagh/sc203-frozen-assets-20261104',
 'aajayagh/sc203-resume-dev-complete-20261104',
 'aajayagh/sc203-sonicmaster-code-20261104',
 'aajayagh/sonicmaster-private-vae-f21265c1',
 'aajayagh/sc203-v25-analysis-wheels',
 'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110',
 'lquangnhtt/sc203-v5-offline-assets-20261106',
 'lquangnhtt/sc203-v23-prepared-f0-20261111',
]
KERNELS=[
 'aajayagh/sc203-v25-k0-stage-aajayagh-r1',
 'aajayagh/sc203-v29-test-stage-r1',
 'aajayagh/sc203-v25-w1-audio-aajayagh-r2',
 'lquangnhtt/sc203-v29-train-stage-r1',
 'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1',
 'lquangnhtt/sc203-v25-t6-vocals-train198-r1',
 'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110',
]
MOUNT_DATASETS=[DATASETS[0],DATASETS[4],DATASETS[5],DATASETS[6]]
MOUNT_KERNELS=[KERNELS[0],KERNELS[1],KERNELS[-1]]
IMAGE='gcr.io/kaggle-private-byod/python@sha256:de153e6d303881930c51286216393d56f56b26458d0661350305a1e8144eea01'

def accounts():return [r['account'] for r in read_json(BASE/'registration.json')['rows'] if r.get('api_check')=='PASS']
def utc():return datetime.now(timezone.utc).isoformat()
def emit(**data):print(json.dumps(data),flush=True)

def grant():
    recipients=accounts();rows=[]
    for kind,refs in [('dataset',DATASETS),('kernel',KERNELS)]:
        for ref in refs:
            try:
                result=grant_inputs(recipients,**{kind+'s':[ref]})[0]
                rows.append(result);emit(event='INPUT_SHARED',kind=kind,ref=ref,recipients=len(recipients))
            except Exception as error:
                rows.append(dict(ref=ref,kind=kind,status='FAILED',error_type=type(error).__name__))
                emit(event='INPUT_SHARE_FAILED',kind=kind,ref=ref,error_type=type(error).__name__)
            write_json(BASE/'assets.json',dict(updated_utc=utc(),resources=rows))

def verify(account):
    api=authenticate(account);rows=[]
    for kind,refs in [('dataset',DATASETS),('kernel',KERNELS)]:
        for ref in refs:
            try:
                row=metadata(api,kind,ref)
                assert row['private']
                rows.append(dict(kind=kind,status='PASS',**row))
            except Exception as error:
                rows.append(dict(ref=ref,kind=kind,status='FAIL',error_type=type(error).__name__))
    record=dict(account=account,checked_utc=utc(),gpu_quota=quota(api),resources=rows,
        all_pass=all(r['status']=='PASS' for r in rows))
    path=BASE/'access-readback'/f'{account}.json';path.parent.mkdir(exist_ok=True)
    write_json(path,record)
    emit(event='RECIPIENT_READBACK',account=account,passed=sum(r['status']=='PASS' for r in rows),total=len(rows))

def prepare():
    pins=[]
    for job in ['k0-stage-aajayagh-r1','v29-test-stage-r1']:
        manifest=read_json(Path('outputs/v25/jobs')/job/'manifest.json')
        pin=next(o for o in manifest['outputs'] if o['path'].endswith('/result.json'))
        pins.append(dict(suffix='/'.join(Path(pin['path']).parts[-2:]),sha256=pin['sha256']))
    for account in accounts():
        folder=BASE/'bootstrap'/account;folder.mkdir(parents=True,exist_ok=True)
        path=folder/'manifest.json'
        if path.exists():continue
        config=dict(account=account,pins=pins,mount_slugs=[r.split('/')[1] for r in MOUNT_DATASETS+MOUNT_KERNELS])
        code='''import hashlib,json,subprocess
from pathlib import Path
import torch
CONFIG = CONFIG_VALUE
root=Path('/kaggle/input')
results=[]
for pin in CONFIG['pins']:
    found=[p for p in root.rglob('result.json') if str(p).endswith('/'+pin['suffix'])]
    matches=[p for p in found if hashlib.sha256(p.read_bytes()).hexdigest()==pin['sha256']]
    results.append(dict(suffix=pin['suffix'],expected_sha256=pin['sha256'],pass_=bool(matches)))
mounts={slug:any(p.is_dir() for p in root.rglob(slug)) for slug in CONFIG['mount_slugs']}
gpu_names=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
ok=torch.cuda.is_available() and bool(gpu_names) and all(mounts.values()) and all(r['pass_'] for r in results)
record=dict(status='PASS' if ok else 'FAIL',account=CONFIG['account'],gpu_names=gpu_names,
    cuda_available=torch.cuda.is_available(),torch_version=torch.__version__,mounts=mounts,pins=results,
    scientific_compute=False,audio_decoded=False)
Path('/kaggle/working/sc203-account-bootstrap.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record))
assert ok,'Account bootstrap failed'
'''.replace('CONFIG_VALUE',repr(config))
        (folder/'run.py').write_text(code)
        write_json(path,dict(account=account,kernel_ref=account+'/sc203-account-bootstrap-20261119-r1',
            status='PREPARED',script_sha256=hashlib.sha256(code.encode()).hexdigest(),
            dataset_sources=MOUNT_DATASETS,kernel_sources=MOUNT_KERNELS,created_utc=utc()))
    emit(event='BOOTSTRAPS_PREPARED',count=len(accounts()))

def submit(account):
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest,ApiGetKernelRequest
    from requests.exceptions import HTTPError
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    folder=BASE/'bootstrap'/account;path=folder/'manifest.json';row=read_json(path)
    assert read_json(BASE/'access-readback'/f'{account}.json')['all_pass']
    if row['status']!='PREPARED':
        emit(event='BOOTSTRAP_PRESERVED',account=account,status=row['status']);return
    api=authenticate(account)
    try:
        status=api.kernels_status(row['kernel_ref']).status.name
        row.update(status=status,existing_ref=True);write_json(path,row)
        emit(event='BOOTSTRAP_ALREADY_EXISTS',account=account,status=status);return
    except HTTPError as error:
        assert error.response.status_code in [403,404]
    seen=set()
    for page in range(1,101):
        kernels=api.kernels_list(mine=True,user=account,search='sc203',page=page,page_size=100) or []
        seen.update(k.ref for k in kernels if k.ref.startswith(account+'/sc203-'))
        if not kernels:break
    else:raise RuntimeError('Incomplete owner listing')
    assert row['kernel_ref'] not in seen
    fresh=quota(api);assert fresh['available_hours']>.1
    code=(folder/'run.py').read_text();assert hashlib.sha256(code.encode()).hexdigest()==row['script_sha256']
    request=ApiSaveKernelRequest();request.slug=row['kernel_ref'];request.new_title='SC203 account bootstrap 20261119 r1'
    request.text=code;request.language='python';request.kernel_type='script';request.is_private=True
    request.enable_gpu=True;request.enable_tpu=False;request.enable_internet=False
    request.machine_shape='NvidiaTeslaT4';request.docker_image=IMAGE;request.docker_image_pinning_type='original'
    request.session_timeout_seconds=900;request.dataset_data_sources=row['dataset_sources']
    request.kernel_data_sources=row['kernel_sources'];request.competition_data_sources=[]
    row.update(status='SUBMITTING',submitted_utc=utc(),quota_before=fresh,
        exact_ref_absent=True,authenticated_owner_listing=True)
    write_json(path,row)
    with api.build_kaggle_client() as client:result=client.kernels.kernels_api_client.save_kernel(request)
    row.update(version=result.version_number,kernel_id=result.kernel_id)
    if result.error or result.invalid_dataset_sources or result.invalid_kernel_sources:
        row.update(status='REJECTED',platform_error=result.error,
            invalid_datasets=list(result.invalid_dataset_sources),invalid_kernels=list(result.invalid_kernel_sources))
    else:
        observed=metadata(api,'kernel',row['kernel_ref'])
        assert observed['private'] and observed['source_sha256']==row['script_sha256']
        row.update(status='SUBMITTED',private_verified=True)
    write_json(path,row);emit(event='BOOTSTRAP_SUBMIT',account=account,status=row['status'],error=row.get('platform_error'))

def poll(account):
    import requests
    path=BASE/'bootstrap'/account/'manifest.json';row=read_json(path)
    if row['status'] in ['PREPARED','REJECTED']:emit(account=account,status=row['status']);return
    api=authenticate(account);row['status']=api.kernels_status(row['kernel_ref']).status.name
    row['checked_utc']=utc();write_json(path,row)
    if row['status'] in ['COMPLETE','ERROR']:
        for page in output_pages(api,row['kernel_ref']):
            for entry in page.files:
                if entry.file_name=='sc203-account-bootstrap.json':
                    response=requests.get(entry.url,timeout=30);response.raise_for_status()
                    assert len(response.content)<100000
                    result=response.json();write_json(path.with_name('result.json'),result)
                    row['bootstrap_pass']=result['status']=='PASS';row['gpu_names']=result['gpu_names']
                    row['quota_after']=quota(api);write_json(path,row)
    emit(event='BOOTSTRAP_STATUS',account=account,status=row['status'],passed=row.get('bootstrap_pass'))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['grant','verify','prepare','submit','poll'])
    parser.add_argument('account',nargs='?');args=parser.parse_args()
    if args.action=='grant':grant()
    elif args.action=='prepare':prepare()
    else:
        for account in ([args.account] if args.account else accounts()):
            try:globals()[args.action](account)
            except Exception as error:
                emit(event='ACTION_FAILED',action=args.action,account=account,error_type=type(error).__name__,
                    http_status=getattr(getattr(error,'response',None),'status_code',None))

if __name__=='__main__':main()
