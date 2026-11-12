"""Read back the one rejected private grant and its original recipient access."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
prior = base / 'v21/private-grants/2026-11-12T050453.802658+0000/result.json'
rejected = read(prior)
assert rejected['owner'] == 'sirvesta128' and rejected['http_status'] == 403
assert rejected['recipients'] == ['lquangnhtt']
dest = base / 'v23/gate-permission-readback' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/private gate grant readback: authority=5e/W.6 and existing private sharing; duplicate check=one rejected SetIamPolicy receipt, no new write; accounts=sirvesta128 then lquangnhtt, read-only/GPU=0. Verify original owner/version/source and effective recipient access before choosing an allowed transport remedy.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from common import redact
from grant_private_inputs import members
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
from kagglesdk.security.types.iam_service import GetIamPolicyRequest
from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType

source = Path(rejected['original_submission']['path'])
identity = read(source)
spec = read(source.with_name('spec.json'))
record = dict(utc=utc(), documents=documents, rejected=dict(path=str(prior), sha256=sha(prior)),
              ref=rejected['ref'], observations=[], permission_writes=0, new_jobs=0,
              metric_calls=0, gpu_hours=0)
for account in ['sirvesta128', 'lquangnhtt']:
    session = None
    item = dict(account=account)
    try:
        session = Session(account, dest / account / 'transport', {'GetKernel', 'GetIamPolicy'}, read_only_account_lock=True)
        with session.api.build_kaggle_client() as client:
            req = ApiGetKernelRequest()
            req.user_name, req.kernel_slug = spec['ref'].split('/')
            kernel = client.kernels.kernels_api_client.get_kernel(req)
            assert kernel.metadata.is_private and kernel.metadata.current_version_number == identity['version']
            assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
            item.update(status='ORIGINAL_PRIVATE_SOURCE_READ', version=identity['version'], source_sha256=spec['script_sha256'])
            if account == rejected['owner']:
                rid = KaggleResourceId()
                rid.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_KERNELS
                rid.id = identity['kernel_id']
                policy_request = GetIamPolicyRequest()
                policy_request.resource_id = rid
                policy = client.security.iam_client.get_iam_policy(policy_request)
                assert policy.owner.user.avatar.user_name == account
                (dest / 'owner-policy.json').write_text(json.dumps(policy.to_dict(), indent=2) + '\n')
                item['recipient_is_viewer'] = ('user', 'lquangnhtt') in members(policy).get('CANONICAL_ROLE_VIEWER', set())
    except BaseException as exc:
        item.update(status='READBACK_UNAVAILABLE', error_type=type(exc).__name__, http_status=getattr(exc, 'status', None), message=redact(str(exc)))
    finally:
        if session:
            session.close()
    record['observations'].append(item)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/private gate grant readback: original denied write not repeated; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile rejected original gate input grant',
           'Inspect owner policy and recipient readback. Retain original scored owners and use an allowed private transport or original-owner gate if access is blocked; never repeat metric requests. Finish original F0 collections.', [dest])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), observations=record['observations'])), flush=True)
