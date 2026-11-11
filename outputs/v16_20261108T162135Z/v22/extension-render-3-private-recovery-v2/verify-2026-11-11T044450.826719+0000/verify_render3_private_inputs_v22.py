"""Read-only verification of the unique private-copy recovery's datasets."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', '.qa/v21/scripts']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from common import artifact, redact
from extension_render_worker import sha as large_sha


def main():
    docs = reenter()
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from remote_v20c import Session
    import common
    import remote
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    root = Path('outputs/v16_20261108T162135Z/v22/extension-render-3-private-recovery-v2')
    plan = root/'plan.json'
    job, = read(plan)['jobs']
    folder = Path(job['folder'])
    spec, inputs = read(folder/'spec.json'), read(folder/'inputs.json')
    assert spec['account'] == job['account'] == 'mnhcutephoomaique'
    assert not spec['kernels'] and not job['source_refs']
    assert not (folder/'submission-intent.json').exists()
    assert not (folder/'submission.json').exists()
    assert sha(folder/'spec.json') == job['spec_sha256']
    for path in (plan, folder/'spec.json', folder/'inputs.json'):
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes()
    mapping = Path(job['asset_mapping'])
    assert not mapping.exists(), 'Reuse existing verification instead of replacing it'
    transfer_root = root.parent/'render3-private-transfer-v1'
    transfer = read(transfer_root/'plan.json')
    copy_pin = job['private_audio_copy']
    assert sha(copy_pin['path']) == copy_pin['sha256']
    copied = read(copy_pin['path'])
    assert copied['private'] and copied['status'] == 'VERIFIED_PRIVATE_ORIGINAL_INPUT_COPY'
    assert copied['dataset'] == transfer['dataset'] and copied['version'] == 1
    model_pin = job['dataset_evidence']
    assert sha(model_pin['path']) == model_pin['sha256']
    model = read(model_pin['path'])
    assert model['status'] == 'verified_private' and model['dataset'] == job['dataset']
    bootstrap = job['required_bootstrap']
    assert sha(bootstrap['path']) == bootstrap['sha256']
    boot = read(bootstrap['path'])
    assert boot['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
    assert boot['target_account'] == spec['account']
    assert boot['archive_sha256'] == inputs['offline_bootstrap']['archive_sha256']
    assert sha(job['audio_result']['path']) == job['audio_result']['sha256']
    progress('PRE-STEP v22/R private-copy input verification: authority=AUTHORIZATION.md v22 and private SC203 provisioning; duplicate check=committed sole recovery has no intent/submission, original transfer is already complete and reused; account='+spec['account']+', quota=0 GPU. Read-only dataset metadata/listings and local original hashes; no upload, download, metric or model.')
    dest = root/('verify-'+utc().replace(':', ''))
    dest.mkdir(exist_ok=False)
    result = dict(utc=utc(), account=spec['account'], plan=artifact(plan),
        reentry_documents=docs, permission_writes=0, uploads=0, downloads=0, new_jobs=0, metric_calls=0)
    session = None
    original_mutex = remote.mutex
    def bounded_mutex(kind='cpu-worker'):
        if kind != 'remote-read-'+spec['account']:
            return original_mutex(kind)
        handle = (common.OUT/('.'+kind+'.lock')).open('a')
        started = time.monotonic()
        while True:
            common.stop()
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                if time.monotonic()-started >= 45:
                    handle.close()
                    raise
                time.sleep(.5)
    remote.mutex = bounded_mutex
    try:
        for name, pin in model['files'].items():
            local = Path('../sonicmaster-kaggle/.qa/kaggle-inputs/assets')/name
            assert local.stat().st_size == pin['bytes'] and large_sha(local) == pin['sha256']
        local_audio = Path('.qa/v21/render3-private-transfer-v1/original')
        for pin in transfer['files']:
            local = local_audio/pin['name']
            assert local.stat().st_size == pin['bytes'] and large_sha(local) == pin['sha256']
        for pin in transfer['metadata']:
            assert sha(pin['path']) == pin['sha256']
            name = Path(pin['path']).relative_to(Path(job['audio_result']['path']).parents[1])
            assert large_sha(local_audio/name) == pin['sha256']
        session = Session(spec['account'], dest/'transport', {'GetDataset', 'ListDatasetFiles'}, read_only_account_lock=True)
        records = []
        with session.api.build_kaggle_client() as client:
            for ref in spec['datasets']:
                request = ApiGetDatasetRequest()
                request.owner_slug, request.dataset_slug = ref.split('/')
                meta = client.datasets.dataset_api_client.get_dataset(request)
                assert meta.ref == ref and meta.is_private
                sizes, token = {}, None
                while True:
                    listing = session.api.dataset_list_files(ref, page_size=100, page_token=token)
                    for member in listing.dataset_files:
                        assert member.name not in sizes
                        sizes[member.name] = member.total_bytes
                    if not listing.next_page_token:
                        break
                    token = listing.next_page_token
                if ref == job['dataset']:
                    assert sizes == {name: pin['bytes'] for name, pin in model['files'].items()}
                elif ref == copied['dataset']:
                    assert meta.id == copied['dataset_id'] and meta.current_version_number == copied['version']
                    assert sizes == copied['files']
                else:
                    assert 'pinned-metric-wheels' in ref
                    assert sizes['offline-wheels.bin'] == inputs['offline_bootstrap']['archive_size']
                records.append(dict(ref=ref, id=meta.id, version=meta.current_version_number, private=True, names_sizes=sizes))
        result.update(status='RECIPIENT_PRIVATE_EXTENSION_DATASETS_VERIFIED', datasets=records,
            file_pins=model['files'], bootstrap=bootstrap, original_audio=job['audio_result'],
            private_audio_copy=copy_pin, local_model_and_audio_hashes_verified=True,
            mounted_hash_verification='Unchanged worker verifies every mounted original audio/model/wheel hash before use')
    except BaseException as exc:
        result.update(status='PARKED_DIAGNOSE_NO_JOB', error_type=type(exc).__name__, message=redact(str(exc)), http_status=getattr(exc, 'status', None))
    finally:
        if session:
            session.close()
        remote.mutex = original_mutex
    (dest/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    paths = [dest]
    if result['status'] == 'RECIPIENT_PRIVATE_EXTENSION_DATASETS_VERIFIED':
        mapping.write_text(json.dumps(dict(account=spec['account'], status='verified_private',
            dataset_sources=spec['datasets'], receipts=[artifact(dest/'result.json')], file_pins=model['files'],
            dataset_versions={r['ref']:r['version'] for r in result['datasets']},
            plan_sha256=sha(plan), spec_sha256=sha(folder/'spec.json')), indent=2)+'\n')
        paths.append(mapping)
    else:
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — render-3 private inputs parked\n\n- Item: '+result['error_type']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one read-only verification; no job.\n- Next alternative: diagnose exact evidence; preserve original transfer and continue independent work.\n- User decision: none for authorized alternatives.\n')
        paths.append('docs/v21/BLOCKED.md')
    (dest/'verify_render3_private_inputs_v22.py').write_text(Path(__file__).read_text())
    progress('RESULT v22/R private-copy input verification: '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v22 verify original-byte private recovery inputs', 'Submit the sole diagnosed recovery after fresh quota; preserve all existing scorers; continue full-text research and matched DFT preparation.', paths)
    print(json.dumps(dict(status=result['status'], receipt=str(dest/'result.json'))), flush=True)
    if result['status'].startswith('PARKED'):
        raise SystemExit(2)


if __name__ == '__main__':
    main()
