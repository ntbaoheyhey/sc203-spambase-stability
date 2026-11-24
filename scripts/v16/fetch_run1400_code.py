"""Read the exact authorized inference kernel to trace baseline evaluation."""
from common import *
from remote import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest


def main():
    ctx = launch('fetch-run1400-code', __file__, device='network',
                 parameters={'kernel': 'aajayagh/sonicmaster-1400-infer-1', 'read_only': True})
    dest = OUT/'run1400-code'; dest.mkdir()
    local = OUT/'local-only/run1400-code'; local.mkdir()
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'], submissions=0))
    session = None
    try:
        session = Session('aajayagh', dest/'remote', {'GetKernel'}, read_only_account_lock=True)
        req = ApiGetKernelRequest(); req.user_name='aajayagh'; req.kernel_slug='sonicmaster-1400-infer-1'
        session.operation='read_exact_run1400_kernel_code'
        with session.api.build_kaggle_client() as client:
            result = client.kernels.kernels_api_client.get_kernel(req)
        assert result.metadata.is_private
        path = local/'kernel-source.txt'; path.write_text(result.blob.source)
        receipt = dict(utc=now(), status='FETCHED', source=artifact(path),
                       version=result.metadata.current_version_number,
                       kernel_type=result.blob.kernel_type, submissions=0)
    except BaseException as error:
        receipt = dict(utc=now(), status='BLOCKED_NO_RETRY', error_type=type(error).__name__,
                       http_status=getattr(error, 'status', None), message=redact(str(error)))
    finally:
        if session: session.close()
    put(dest/'result.json', receipt)
    record(ctx, 'v16_fetch_run1400_code', [dest/'intent.json', dest/'result.json'], status=receipt['status'])
    print(json.dumps(receipt), flush=True)


if __name__ == '__main__':
    main()
