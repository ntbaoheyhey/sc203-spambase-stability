"""Read-only input attachment inventory for the two authorized accounts."""
import json
from pathlib import Path
import sys
sys.path.insert(0, 'scripts/v16')
from common import put, now
from remote import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest

account = sys.argv[1]
folder = Path('outputs/v16_20261108T162135Z/v20b/accounts')/account/'generation-assets'
session = Session(account, folder/'transport', {'GetKernel'}, read_only_account_lock=True)
try:
    req=ApiGetKernelRequest()
    req.user_name=account
    req.kernel_slug='sonicmaster-1400-infer-1' if account=='aajayagh' else 'sc203-v16-val64-20261108-a1'
    session.operation='v20_read_existing_generation_inputs'
    with session.api.build_kaggle_client() as c: r=c.kernels.kernels_api_client.get_kernel(req)
    meta=r.metadata
    result=dict(utc=now(),ref=meta.ref,private=meta.is_private,
        datasets=list(meta.dataset_data_sources),kernels=list(meta.kernel_data_sources))
    put(folder/'result.json', result)
    print(json.dumps(result))
finally:
    session.close()
