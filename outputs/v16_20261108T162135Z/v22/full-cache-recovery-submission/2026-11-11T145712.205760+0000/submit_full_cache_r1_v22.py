"""First-submit the diagnosed smaller CPU recovery; retain sanitized rejection detail."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def main():
    documents = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    folder = root/'v20b/full-cache-r1-v22'
    original = root/'v20b/full-train-cache-v22'
    spec = read(pin(folder/'spec.json')['path'])
    inputs = read(pin(folder/'inputs.json')['path'])
    preparation = pin(root/'v22/full-cache-owner-recovery-v1/receipt.json')
    prepared = read(preparation['path'])
    assert prepared['status'] == 'PREPARED_ORIGINAL_OWNER_METADATA_RECOVERY'
    assert prepared['total_tests'] == 46 and prepared['new_script_bytes'] < 1_000_000
    assert pin(prepared['absence']['path']) == prepared['absence']
    assert read(prepared['absence']['path'])['status'] == 'REJECTED_NO_REMOTE_IDENTITY'
    assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
    assert not (original/'submission.json').exists()
    old = read(pin(original/'spec.json')['path'])
    assert spec['account'] == old['account'] == 'lquangnhtt' and not spec['gpu']
    assert spec['kernels'] == old['kernels'] and spec['datasets'] == old['datasets']
    assert spec['timeout_s'] == old['timeout_s'] == prepared['timeout_seconds']
    assert pin(spec['script'])['sha256'] == spec['script_sha256']
    binding = read(pin(original/'launch-access-binding.json')['path'])
    assert binding['status'] == 'PASS_ORIGINAL_FULL_CACHE_LAUNCH_BINDINGS'
    verified = binding['recipient_verification']
    assert pin(verified['path']) == verified
    access = read(verified['path'])
    assert access['status'] == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    assert access['account'] == spec['account']
    assert {row['ref'] for row in access['inputs']} == set(spec['kernels'])
    for row in access['inputs']:
        assert pin(row['receipt']['path']) == row['receipt']
    before = read(original/'inputs.json')
    for key in ('cache', 'offline_bootstrap', 'model_files', 'gate_archive', 'gate_members', 'worker_deadline_seconds'):
        assert inputs[key] == before[key]
    for key, value in before['source_hashes'].items():
        assert inputs['source_hashes'][key] == value
    registry = root/'v20b/kaggle-runs.json'
    assert not any(row['ref'] == spec['ref'] for row in read(registry)['runs'])
    destination = root/'v22/full-cache-recovery-submission'/utc().replace(':', '')
    destination.mkdir(parents=True)
    shutil.copyfile(__file__, destination/Path(__file__).name)
    progress('PRE-STEP v22/full-cache first diagnosed CPU recovery: authority=v22 pre-metric infrastructure recovery and 5e; '
             'duplicate check=original rejection proven absent, new immutable ref has no intent/registry entry; '
             'account=lquangnhtt/GPU=0. Same 42 verified private original inputs, pins, timeout and runtime; '
             'smaller metadata transport passed 46 tests. Capture sanitized server rejection detail without retries.')
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from common import redact
    import kaggle_job
    import requests
    send = requests.adapters.HTTPAdapter.send

    def capture(adapter, request, **kwargs):
        response = send(adapter, request, **kwargs)
        if urlsplit(request.url).path.endswith('/SaveKernel') and response.status_code >= 400:
            body = response.text
            for name in ('KAGGLE_API_TOKEN', 'KAGGLE_KEY'):
                value = os.environ.get(name)
                if value:
                    body = body.replace(value, '[REDACTED]')
            body = re.sub(r'KGAT_[A-Za-z0-9]+', '[REDACTED]', body)
            body = redact(body).replace(str(Path.home()), '<HOME>')
            (destination/'rejection-body.json').write_text(json.dumps(dict(
                utc=utc(), http_status=response.status_code, body=body[:12000], truncated=len(body)>12000), indent=2)+'\n')
        return response

    requests.adapters.HTTPAdapter.send = capture
    try:
        kaggle_job.submit(folder, spec)
    finally:
        requests.adapters.HTTPAdapter.send = send
    result = read(folder/'submission-result.json')
    (destination/'receipt.json').write_text(json.dumps(dict(utc=utc(), documents=documents,
        preparation=preparation, private_binding=pin(original/'launch-access-binding.json'),
        result=result, remote_retries=0, gpu_hours=0, metric_calls=0), indent=2)+'\n')
    paths = [destination, folder, registry, 'registry/v20-runs.jsonl']
    if result['status'] != 'SUBMITTED_VERIFIED_PRIVATE_CPU':
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## '+utc()+' — smaller full-cache recovery parked\n\n- Item: '+result['status']+
                '.\n- Evidence: `'+str(destination/'receipt.json')+'`; sanitized rejection detail if present.\n'
                '- Attempts: original HTTP400 plus one distinct smaller recovery; no metric/model/GPU.\n'
                '- Next alternative: diagnose exact response and reconcile returned identity before any action; continue blend frontier.\n'
                '- User decision: none for permitted diagnosis; no resubmission of an existing identity.\n')
        paths.append(blocked)
    progress('RESULT v22/full-cache CPU recovery: '+result['status']+'; evidence='+str(destination/'receipt.json'))
    checkpoint('v22 submit smaller full-cache CPU recovery',
        'Monitor and collect full-cache-r1-v22 original result; continue remaining blend owners from certified sparse predecessor. '
        'F0 training awaits full cache, matched measured budget and fresh real quota.', paths)
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
