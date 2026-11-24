"""Read one approved account's quota or the existing WS4 input metadata once."""
from common import *
from remote import Session
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('mode',choices=['quota','input'])
parser.add_argument('--account',choices=['aajayagh','lquangnhtt'],required=True)
args = parser.parse_args()
phase = 'second-model-gpu-' + args.mode + '-' + args.account + '-sdkfix1'
ctx = launch(phase,'scripts/v15/second_model_gpu_preflight_sdkfix1.py',device='network',parameters={'mode':args.mode,'account':args.account,'submit':False})
dest = OUT/'second-model/gpu-preflight'/phase
dest.mkdir(parents=True)
session = None
result = {'account':args.account,'mode':args.mode,'gpu_submissions':0,'new_datasets':0,'r2_routes_retried':False}
try:
    endpoints = {'GetAcceleratorQuotaStatistics'} if args.mode=='quota' else {'GetDataset','ListDatasetFiles'}
    session = Session(args.account,dest/'transport',endpoints)
    if args.mode == 'quota':
        session.operation = 'second_model_fresh_quota'
        from second_model_quota_sdk import fetch_quota
        q = fetch_quota(session.api); g = q.gpu_quota
        result.update(status='verified',total_hours=g.total_time_allowed.total_seconds()/3600,
            used_hours=g.time_used.total_seconds()/3600,reserved_hours=g.time_reserved.total_seconds()/3600,
            available_hours=(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,
            reset_utc=str(q.quota_refresh_time))
    else:
        source = args.account+'/sc203-development-20261106'
        # This is a separate existing WS4 validation dataset, never the blocked R2 ref.
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
        session.operation = 'second_model_existing_private_input'
        request = ApiGetDatasetRequest()
        request.owner_slug,request.dataset_slug = source.split('/')
        with session.api.build_kaggle_client() as client:
            metadata = client.datasets.dataset_api_client.get_dataset(request)
        assert metadata.is_private and metadata.ref == source
        listing = session.api.dataset_list_files(source,page_size=100)
        assert not listing.next_page_token
        files = [{'name':f.name,'bytes':f.total_bytes} for f in listing.dataset_files]
        result.update(status='verified_private_inventory',dataset=source,private=True,files=files,
            content_hash='must match pinned archive inside kernel before model loading')
except BaseException as error:
    result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',None),
        operation=session.operation if session else 'authenticate',
        action='stop this WS4 GPU route; no retry with same credential/call')
finally:
    if session:session.close()
    result['utc'] = now()
    put(dest/'result.json',result)
    record(ctx,'v15_'+phase.replace('-','_'),[dest/'result.json'],status=result['status'])
print(json.dumps(result))
