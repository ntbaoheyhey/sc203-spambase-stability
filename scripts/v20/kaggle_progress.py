"""Bounded read-only live progress; disconnecting does not stop the kernel."""
import argparse
import json
from pathlib import Path
import signal
import sys
sys.path.insert(0, 'scripts/v16')
from common import now, redact, put, stop
from remote_v20c import Session, ACCOUNTS


def main(folder):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelSessionLogsStreamRequest
    folder = Path(folder)
    spec = json.loads((folder/'spec.json').read_text())
    saved = json.loads((folder/'submission.json').read_text())
    ref = saved['ref'].removeprefix('/code/')
    account, slug = ref.split('/')
    assert account == spec['account'] and account in ACCOUNTS
    assert saved['version'] == 1
    stop()
    dest = folder/'polls'/('stream-'+now().replace(':',''))
    dest.mkdir(parents=True)
    session = Session(account, dest, {'GetKernelSessionLogsStream'}, read_only_account_lock=True)
    response = None
    lines = []
    expired = [False]
    outcome = 'STREAM_ENDED'
    def expire(*_):
        expired[0] = True
        raise TimeoutError('Bounded observer read finished')
    previous = signal.signal(signal.SIGALRM, expire)
    try:
        session.operation = 'read_only_bounded_live_progress'
        request = ApiGetKernelSessionLogsStreamRequest()
        request.user_name = account
        request.kernel_slug = slug
        # The logs API resolves the active session when version_label is absent.
        # Its version label is not the numeric notebook version returned by save.
        request.wait_for_logs_url_seconds = 1
        signal.alarm(15)
        with session.api.build_kaggle_client() as client:
            response = client.kernels.kernels_api_client.get_kernel_session_logs_stream(request)
            for line in response.iter_lines(chunk_size=1, decode_unicode=True):
                if line:
                    lines.append(line if isinstance(line, str) else line.decode('utf-8','replace'))
                if len(lines) >= 20000:
                    outcome = 'OBSERVATION_LINE_LIMIT'
                    break
    except BaseException as error:
        if isinstance(error, (KeyboardInterrupt, SystemExit)):
            raise
        outcome = 'BOUNDED_READ_COMPLETE' if expired[0] else 'READ_UNAVAILABLE'
        error_type = type(error).__name__
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
        if response is not None:
            response.close()
        session.close()
    (dest/'live.redacted.log').write_text(redact('\n'.join(lines)))
    counters = []
    for line in lines:
        if not line.startswith('data: '):
            continue
        try:
            event = json.loads(line[6:])
            value = json.loads(event['data'])
            if not isinstance(value, dict):
                continue
            selected = {k:value[k] for k in ('completed','total','expected','completed_records','sources','phase','row') if k in value}
            if selected:
                counters.append(dict(elapsed_seconds=event.get('time'), **selected))
        except (ValueError, KeyError, TypeError):
            continue
    result = dict(utc=now(),status=outcome,ref=ref,observed_lines=len(lines),
        latest_progress=counters[-1] if counters else None,
        read_error_type=locals().get('error_type'),new_jobs=0,metric_calls=0,job_interrupted=False)
    put(dest/'summary.json',result)
    print(json.dumps(result))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder')
    main(parser.parse_args().folder)
