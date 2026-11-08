"""Collect one completed private attempt, preserving raw files and manifest hashes."""
from common import *
from remote import Session
from second_model_quota_sdk import fetch_quota
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest

ctx=launch('apollo-gpu-collect-hostfix','scripts/v15/collect_apollo_gpu_hostfix.py',device='network')
folder=OUT/'second-model/gpu-attempt-a1';dest=folder/'collected-hostfix';dest.mkdir()
local=OUT/'local-only/apollo-gpu-a1-hostfix';local.mkdir()
ref=read(folder/'identity-verified.json')['kernel']
session=None;result={'utc':now(),'kernel':ref,'submit_calls':0,'downloaded':[]}
try:
    session=Session('lquangnhtt',dest/'transport',{'GetKernelSessionStatus','ListKernelSessionOutput','GetAcceleratorQuotaStatistics'})
    session.operation='confirm_terminal_before_download'
    status=session.api.kernels_status(ref).status.name
    assert status in ['COMPLETE','ERROR','CANCELLED'], status
    request=ApiListKernelSessionOutputRequest();request.user_name,request.kernel_slug=ref.split('/')
    while True:
        session.operation='list_completed_ws4_output'
        with session.api.build_kaggle_client() as client:
            response=client.kernels.kernels_api_client.list_kernel_session_output(request)
        if response.log:
            log=local/('kernel-'+str(len(result['downloaded']))+'.raw.log')
            with log.open('x') as f:f.write(response.log)
            with (dest/(log.stem+'.redacted.log')).open('x') as f:f.write(redact(response.log))
        for item in response.files:
            stop();name=Path(item.file_name)
            assert not name.is_absolute() and '..' not in name.parts
            target=local/name;target.parent.mkdir(parents=True,exist_ok=True)
            session.operation='download_ws4_output';url=session.requests.utils.urlparse(item.url); assert url.scheme=='https' and url.hostname=='www.kaggleusercontent.com'; session.storage_hosts.add(url.hostname)
            stream=session.requests.get(item.url,stream=True,timeout=(45,1800),allow_redirects=False)
            assert stream.status_code==200
            with target.open('xb') as f:
                for block in stream.iter_content(8*1024*1024):f.write(block)
            result['downloaded'].append({'path':str(target),'sha256':sha(target),'bytes':target.stat().st_size})
        if not response.next_page_token:break
        request.page_token=response.next_page_token
    root=local/'sc203-v15-apollo-t4'
    manifest=read(root/'artifact-manifest.json')
    for name,pin in manifest['files'].items():
        assert sha(root/name)==pin['sha256'] and (root/name).stat().st_size==pin['bytes']
    for path in root.rglob('*'):
        if path.is_file() and path.suffix in ['.json','.log']:
            target=dest/path.relative_to(root);target.parent.mkdir(parents=True,exist_ok=True)
            content=path.read_text();clean=redact(content)
            with target.open('x') as f:f.write(clean)
    session.operation='fresh_quota_after_ws4'
    q=fetch_quota(session.api);g=q.gpu_quota
    quota={'utc':now(),'total_hours':g.total_time_allowed.total_seconds()/3600,
        'used_hours':g.time_used.total_seconds()/3600,'reserved_hours':g.time_reserved.total_seconds()/3600,
        'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,'refresh_utc':str(q.quota_refresh_time)}
    put(dest/'quota-after.json',quota)
    result.update(status='verified_download',manifest_verified=True,
        inference_status=read(root/'inference-result.json')['status'] if (root/'inference-result.json').exists() else 'no_inference_result',
        failure=read(root/'failure.json') if (root/'failure.json').exists() else None)
except BaseException as error:
    result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',None),message=redact(str(error)))
finally:
    if session:session.close()
    put(dest/'collection-result.json',result)
    record(ctx,'v15_apollo_gpu_collect_hostfix',list(dest.glob('*.json')),status=result['status'])
print(json.dumps({k:v for k,v in result.items() if k!='downloaded'}))
