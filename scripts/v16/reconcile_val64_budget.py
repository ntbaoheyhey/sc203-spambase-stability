"""Read only the completed WS4 kernel and reconcile its conservative budget."""
from common import *
from remote import Session
from quota_sdk import fetch_quota
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest


def main():
    ctx = launch('reconcile-val64-budget', 'scripts/v16/reconcile_val64_budget.py', device='network',
                 parameters={'kernel': 'lquangnhtt/sc203-v16-val64-20261108-a1', 'submissions': 0})
    dest = OUT/'val64-budget-final'; dest.mkdir()
    put(dest/'intent.json', dict(utc=now(), **ctx['parameters'], read_only=True))
    session = None
    result = dict(utc=now(), status='BLOCKED_RESERVATION_RETAINED', t4_hours_reserved=1., submissions=0)
    try:
        session = Session('lquangnhtt', dest/'remote',
                          {'GetKernel', 'GetKernelSessionStatus', 'GetAcceleratorQuotaStatistics'},
                          read_only_account_lock=True)
        ref = ctx['parameters']['kernel']
        session.operation = 'read_completed_ws4_metadata'
        req = ApiGetKernelRequest(); req.user_name, req.kernel_slug = ref.split('/')
        with session.api.build_kaggle_client() as client:
            meta = client.kernels.kernels_api_client.get_kernel(req).metadata
        assert meta.is_private and meta.machine_shape == 'NvidiaTeslaT4'
        session.operation = 'confirm_ws4_terminal_status'
        assert session.api.kernels_status(ref).status.name == 'COMPLETE'
        session.operation = 'read_lquangnhtt_quota_after_ws4'
        q = fetch_quota(session.api); g = q.gpu_quota
        quota = dict(utc=now(), used_hours=g.time_used.total_seconds()/3600,
            reserved_hours=g.time_reserved.total_seconds()/3600,
            total_hours=g.total_time_allowed.total_seconds()/3600,
            available_hours=(g.total_time_allowed-g.time_used-g.time_reserved).total_seconds()/3600,
            reset_utc=str(q.quota_refresh_time))
        logpath = OUT/'local-only/kaggle-val64-collected-v2/kernel.raw.log'
        times = [float(x) for x in re.findall(r'"time"\s*:\s*([0-9.]+)', logpath.read_text())]
        assert times
        seconds = max(times)
        conservative = 2*(seconds+600)/3600
        result.update(status='COMPLETE_UNDER_RESERVED_CAP' if conservative <= 1 else 'REVIEW_RUNTIME_CAP',
            quota_after=quota, version=meta.current_version_number, private=True,
            logged_runtime_seconds=seconds, assumed_t4_count=2,
            startup_finalization_margin_seconds=600, conservative_t4_hours=conservative,
            log=artifact(logpath), exact_bill_available=False,
            accounting='Keep full 1.0 T4-hour charged reservation; no credit and no additional launch authorization.')
        ledger = Path('registry/v16-gpu-ledger.jsonl')
        with ledger.open('a+') as f:
            fcntl.flock(f, fcntl.LOCK_EX); f.seek(0)
            entries = [json.loads(line) for line in f if line.strip()]
            ident = 'v16_ws4_val64_final_reservation_reconcile'
            assert ident not in [r['entry_id'] for r in entries]
            f.write(json.dumps(dict(entry_id=ident, utc=now(), account='lquangnhtt',
                kind='completed_reservation_retained', t4_hours=0, kernel=ref,
                original_reservation='v16_ws4_val64_reservation',
                charged_total_t4_hours=1., conservative_runtime_t4_hours=conservative,
                exact_bill_available=False, result_path=str(dest/'result.json')))+'\n')
            f.flush(); os.fsync(f.fileno())
    except BaseException as error:
        result.update(error_type=type(error).__name__, http_status=getattr(error, 'status', None),
                      message=redact(str(error)))
    finally:
        if session: session.close()
    result['utc'] = now(); put(dest/'result.json', result)
    record(ctx, 'v16_val64_budget_final', [dest/'intent.json', dest/'result.json'], status=result['status'])
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
