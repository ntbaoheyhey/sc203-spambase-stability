"""Submit the single pinned WS4 attempt with typed SDK and immutable intent."""
from common import *
from remote import Session
from second_model_quota_sdk import fetch_quota


def build_request(meta, source):
    from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest
    request = ApiSaveKernelRequest()
    request.slug = meta['id']
    request.new_title = meta['title']
    request.text = source
    request.language = 'python'
    request.kernel_type = 'script'
    request.is_private = True
    request.enable_gpu = True
    request.enable_tpu = False
    request.enable_internet = True
    request.machine_shape = 'NvidiaTeslaT4'
    request.session_timeout_seconds = 2700
    request.dataset_data_sources = meta['dataset_sources']
    request.kernel_data_sources = []
    request.competition_data_sources = []
    return request


def main():
    ctx = launch('apollo-gpu-submit-isolated', 'scripts/v15/submit_apollo_gpu_isolated.py', device='network')
    folder = OUT/'second-model/gpu-attempt-a1'
    assert not (folder/'submission-intent.json').exists(), 'Reconcile, never resend an intent'
    prepared = read(folder/'prepared.json')
    for key in ['script', 'metadata', 'spec']:
        assert sha(prepared[key]['path']) == prepared[key]['sha256']
    assert read(OUT/'second-model/cpu-stop-result.json')['stopped']
    meta = read(folder/'kernel-metadata.json')
    assert meta['is_private'] and meta['id'].startswith('lquangnhtt/')
    request = build_request(meta, Path(prepared['script']['path']).read_text())
    rows = [json.loads(line) for line in (V8/'budget-ledger-accounts.jsonl').read_text().splitlines() if line]
    used = {a: sum(r['t4_hours'] for r in rows if r['account'] == a) for a in ['aajayagh','lquangnhtt']}
    total = sum(used.values())
    snapshots = {'aajayagh': read(folder/'quota-aajayagh.json')}
    assert dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(snapshots['aajayagh']['utc']) < dt.timedelta(minutes=15)
    session = None
    outcome = {'utc': now(), 'kernel': meta['id'], 'status': 'preflight', 'resubmit_allowed': False}
    try:
        for account in ['lquangnhtt']:
            session = Session(account, folder/('quota-isolated-'+account), {'GetAcceleratorQuotaStatistics','SaveKernel','GetKernel','GetKernelSessionStatus'})
            session.operation = 'fresh_quota_before_ws4_submission'
            q = fetch_quota(session.api); g = q.gpu_quota
            snapshots[account] = {'utc': now(), 'total_hours':g.total_time_allowed.total_seconds()/3600,
                'used_hours':g.time_used.total_seconds()/3600, 'reserved_hours':g.time_reserved.total_seconds()/3600,
                'available_hours':(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,
                'refresh_utc':str(q.quota_refresh_time)}
            put(folder/('quota-'+account+'.json'),snapshots[account])
            if account != 'lquangnhtt': session.close(); session = None
        chosen = max(snapshots, key=lambda a:snapshots[a]['available_hours'])
        assert chosen == 'lquangnhtt'
        estimate = 1.5; margin = 1.25*estimate
        cap = snapshots[chosen]['total_hours']-1
        assert total+margin <= 58 and used[chosen]+margin <= cap
        assert snapshots[chosen]['available_hours'] >= margin+1 and margin <= 2
        put(folder/'budget-gate.json',{'utc':now(),'decision':'PASS','by_account_before':used,
            'total_before':total,'estimate_t4_hours':estimate,'margin':1.25,'gate_estimate':margin,
            'projected_total':total+margin,'total_gate':58,'account_cap':cap,'account_projected':used[chosen]+margin,
            'ws4_cap':2,'reserve_without_session':2,'chosen_account':chosen,'quota':snapshots})
        stop()
        put(folder/'submission-intent.json',{'utc':now(),'kernel':meta['id'],'action':'one SaveKernel call',
            'private':True,'script':prepared['script'],'machine_shape':request.machine_shape,
            'session_timeout_seconds':request.session_timeout_seconds,'budget_gate':artifact(folder/'budget-gate.json')})
        session.operation = 'submit_private_ws4_apollo_once'
        with session.api.build_kaggle_client() as client:
            response = client.kernels.kernels_api_client.save_kernel(request)
        submitted = {'utc':now(),'ref':response.ref,'url':response.url,'version':response.version_number,
            'kernel_id':response.kernel_id,'error':redact(response.error or ''),
            'invalid_dataset_sources':list(response.invalid_dataset_sources)}
        put(folder/'submission.json',submitted)
        assert not submitted['error'] and not submitted['invalid_dataset_sources']
        assert submitted['version'] == 1 and submitted['ref'] == meta['id']
        session.operation = 'verify_submitted_private_kernel'
        from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
        verify = ApiGetKernelRequest(); verify.user_name, verify.kernel_slug = meta['id'].split('/')
        with session.api.build_kaggle_client() as client:
            remote = client.kernels.kernels_api_client.get_kernel(verify)
        remote_meta = remote.metadata
        source_hash = hashlib.sha256(remote.blob.source.encode()).hexdigest()
        assert remote_meta.is_private and remote_meta.ref == meta['id']
        assert remote_meta.machine_shape == 'NvidiaTeslaT4'
        assert source_hash == prepared['script']['sha256']
        assert list(remote_meta.dataset_data_sources) == meta['dataset_sources']
        put(folder/'identity-verified.json',{'utc':now(),'kernel':meta['id'],'status':'verified_private',
            'machine_shape':remote_meta.machine_shape,'script_sha256':source_hash,'dataset_sources':list(remote_meta.dataset_data_sources)})
        outcome.update(status='submitted_verified_private',version=submitted['version'])
    except BaseException as error:
        outcome.update(status='blocked_reconcile_no_resubmit',error_type=type(error).__name__,
            http_status=getattr(error,'status',None),message=redact(str(error)),
            operation=session.operation if session else 'local_preflight')
    finally:
        if session:session.close()
        outcome['utc'] = now()
        put(folder/'submission-isolated-outcome.json',outcome)
        record(ctx,'v15_apollo_gpu_submission_isolated',list(folder.glob('*.json')),status=outcome['status'])
    print(json.dumps(outcome))


if __name__ == '__main__':main()
