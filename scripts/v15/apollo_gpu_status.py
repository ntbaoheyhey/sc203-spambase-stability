"""Read-only reconciliation of the already sent WS4 intent; never submits."""
from common import *
from remote import Session
import argparse

p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');args=p.parse_args()
stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
ctx=launch('apollo-status-'+stamp,'scripts/v15/apollo_gpu_status.py',device='network')
folder=OUT/'second-model/gpu-attempt-a1';dest=folder/('status-'+stamp);dest.mkdir()
intent=read(folder/'submission-intent.json');submitted=read(folder/'submission.json')
ref=intent['kernel'];assert submitted['version']==1 and submitted['ref'].removeprefix('/code/')==ref
session=None;result={'utc':now(),'kernel':ref,'submit_calls':0}
try:
    session=Session('lquangnhtt',dest/'transport',{'GetKernel','GetKernelSessionStatus'})
    if args.verify:
        from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
        request=ApiGetKernelRequest();request.user_name,request.kernel_slug=ref.split('/')
        session.operation='reconcile_submission_identity_no_resubmit'
        with session.api.build_kaggle_client() as client:
            response=client.kernels.kernels_api_client.get_kernel(request)
        m=response.metadata
        digest=hashlib.sha256(response.blob.source.encode()).hexdigest()
        assert m.ref.removeprefix('/code/')==ref and m.is_private
        assert digest==intent['script']['sha256']
        assert m.machine_shape=='NvidiaTeslaT4'
        assert list(m.dataset_data_sources)==read(folder/'kernel-metadata.json')['dataset_sources']
        put(folder/'identity-verified.json',{'utc':now(),'kernel':ref,'status':'verified_private',
            'machine_shape':m.machine_shape,'script_sha256':digest,'datasets':list(m.dataset_data_sources),
            'submission_format_correction':'API ref has /code/ prefix; original SaveKernel succeeded, no repeat'})
    session.operation='read_ws4_kernel_status'
    response=session.api.kernels_status(ref)
    result.update(status=response.status.name)
except BaseException as error:
    result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',None),message=redact(str(error)))
finally:
    if session:session.close()
    put(dest/'result.json',result)
    record(ctx,'v15_apollo_status_'+stamp,[dest/'result.json'],status=result['status'])
print(json.dumps(result))
