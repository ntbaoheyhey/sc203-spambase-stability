"""Private SC203 Kaggle submit/status/metadata collection; one mutable manifest."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2]/'v25'), str(Path(__file__).resolve().parents[2]/'v24')]
from guards import c4_guard, check_local, job_folder, pre_submit
from dispatch_io import read_json,write_json,read_status,exact_ref_before_submit
from kaggle_access import authenticate, quota, output_pages

IMAGE = 'gcr.io/kaggle-private-byod/python@sha256:de153e6d303881930c51286216393d56f56b26458d0661350305a1e8144eea01'
ADMISSION_STAGE = 'local_guard'


def admission_stage(name):
    global ADMISSION_STAGE
    ADMISSION_STAGE = name


def now():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    write_json(path,value)


def frozen_blend_job(manifest):
    return manifest.get('authority', {}).get('phase') in ('v35-ext-blend', 'v35-val-blend')


@contextmanager
def job_manifest(folder):
    """Hold the same per-job lock across BLEND submission, status reads and collection."""
    path = folder / 'manifest.json'
    manifest = read_json(path)
    if not frozen_blend_job(manifest):
        yield manifest
        return
    directory = Path('.qa/c4')
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / (folder.name + '-manifest.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield read_json(path)  # The submitter may have recorded acceptance while we waited.


def refresh_known_status(path):
    with job_manifest(path.parent) as row:
        row['status'] = read_status(row['account'], row['kernel_ref'])
        row['last_checked_utc'] = now()
        write(path, row)
        return row['status']


def reconcile_kernel_identity(api, manifest):
    from account_pool_c4 import metadata
    remote = metadata(api, 'kernel', manifest['kernel_ref'])
    if not remote['private'] or remote['source_sha256'] != manifest['script_sha256']:
        raise ValueError('Existing reference has different code or visibility')
    if frozen_blend_job(manifest) and (remote['version'] != 1
            or manifest.get('version') not in (None, remote['version'])
            or manifest.get('kernel_id') not in (None, remote['id'])):
        raise ValueError('Frozen BLEND reference differs from its original Kaggle v1')
    manifest.update(version=remote['version'], kernel_id=remote['id'])


def portable_log(text):
    """Normalize ephemeral runtime prefixes; keep transport digests separately."""
    import re
    return re.sub(r'/(Users|home|kaggle|private|tmp)/',
                  lambda match:'<'+match.group(1)+'-root>/',text)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('action', choices=['submit','status','collect'])
    parser.add_argument('folder'); args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]; check_local(root)
    folder = job_folder(root, Path(args.folder))
    with job_manifest(folder) as manifest:
        run_job(args.action, root, folder, manifest)


def run_job(action, root, folder, manifest):
    path = folder/'manifest.json'
    account = manifest['account']
    assert manifest['kernel_ref'].startswith(account+'/sc203-c4-')
    assert shutil.disk_usage(root).free >= 50_000_000_000
    api = authenticate(account)
    if action == 'submit':
        admission_stage('package_and_science_guards')
        from account_pool_c4 import ensure_inputs
        c4_guard(account, manifest['kernel_ref'])
        pre_submit(root, folder, manifest)
        print((root/'docs/lanes/c4/STATE_C4.md').read_text(), flush=True)
        assert manifest['status'] == 'PREPARED'
        assert not manifest.get('v28a_profile_pending'), 'v28a decision profile parity/repackaging is still pending'
        source = (folder/'run.py').read_text()
        assert hashlib.sha256(source.encode()).hexdigest() == manifest['script_sha256']
        committed = subprocess.check_output(['git','show','HEAD:'+str(folder/'run.py')])
        assert committed == source.encode(), 'Commit the exact script before GPU'
        committed_manifest = subprocess.check_output(['git','show','HEAD:'+str(path)])
        assert committed_manifest == path.read_bytes(), 'Commit the exact manifest before submission'
        if folder.name.startswith('v29-'):
            from v29_authority import allowed
            assert allowed(manifest), 'v29 needs committed selection, ruling and fixed test cohort'
            reading = [Path(p) for p in ['docs/v29/REQUEST_v29b.md','docs/v29/REQUEST_v29.md',
                'docs/v29/LEARNING_v29.md', 'docs/v29/PREREG_LOCALISATION.md',
                'docs/v29/TEST_SUBSET_RULING.md', 'docs/v26/STATE.md']]
            manifest['v29_pre_submit_readback'] = [dict(path=str(p),
                sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in reading]
            for pin in manifest['inputs']:
                local = Path(pin['ref']); raw = local.read_bytes()
                assert hashlib.sha256(raw).hexdigest() == pin['sha256'], str(local)
                assert subprocess.check_output(['git', 'show', 'HEAD:'+str(local)]) == raw, str(local)
        if folder.name.startswith(('v26-', 'v28-')):
            # v26 jobs share the established queue/capacity/exact-ref guard.
            # Bind current instructions and require committed prereg bytes.
            reading=[root/'docs/v26'/n for n in ['REQUEST_v26.md','LEARNING_NOTES.md','STATE.md']]
            if (root/'docs/v28/REQUEST_v28.md').exists():
                reading.extend(root/p for p in [
                    'docs/v28/REQUEST_v28.md', 'docs/v28/REQUEST_v28a.md', 'docs/v28/REQUEST_v28b.md', 'docs/v27/LEARNING_v27.md',
                    'docs/v28/LEARNING_v28.md'])
            if (root/'docs/v29/REQUEST_v29.md').exists():
                reading.extend(root/p for p in [
                    'docs/v29/REQUEST_v29.md', 'docs/v29/LEARNING_v29.md'])
            reading.append(Path.home()/'Documents/ChatGPT/sc203-ag-v26/OUTBOX_AG.md')
            manifest['v26_pre_submit_readback']=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in reading]
            for pin in manifest['inputs']:
                if pin['ref'].startswith(('docs/v26/prereg/', 'docs/v28/prereg/')):
                    prereg=Path(pin['ref']);raw=prereg.read_bytes()
                    assert hashlib.sha256(raw).hexdigest()==pin['sha256']
                    assert subprocess.check_output(['git','show','HEAD:'+str(prereg)])==raw
            if folder.name.startswith('v26-k4-p'):
                test_folder=Path('outputs/v25/jobs/v26-k4-tests-r1')
                test_manifest=read_json(test_folder/'manifest.json')
                proof=test_folder/'collected/k4-tests/result.json'
                assert test_manifest['status']=='COMPLETE'
                assert any(o['path']==str(proof) and o['sha256']==hashlib.sha256(proof.read_bytes()).hexdigest() for o in test_manifest['outputs'])
                tested=read_json(proof);assert tested['all_pass'] and tested['tests']==6
                assert all(manifest['source_hashes'][n]==h for n,h in test_manifest['source_hashes'].items())
        if manifest.get('phase_a_contract'):
            contract=manifest['phase_a_contract'];budget_path=Path(contract['path'])
            assert hashlib.sha256(budget_path.read_bytes()).hexdigest()==contract['sha256']
            budget=read_json(budget_path);index=contract['job_index']
            assignment=next(j for j in budget['jobs'] if j['index']==index)
            assert assignment['account']==account and assignment['timeout_s']==manifest['timeout_s']
            assert budget['quality_numbers_read']==0
            # Retain the full historical reservation ledger, including attempts.
            # FOCUS removed the project cap; retry provenance remains required.
            from a_budget import load as phase_a_budget
            reservation=phase_a_budget(root)
            assert folder.name in reservation['current_jobs'], 'Superseded attempt cannot launch'
            if manifest.get('phase_a_repair'):
                repair=manifest['phase_a_repair'];proof=root/repair['result_path']
                assert hashlib.sha256(proof.read_bytes()).hexdigest()==repair['sha256']
                smoke=read_json(proof)
                assert smoke['status']=='COMPLETE_A_FP16_REPAIR_SMOKE' and smoke['all_pass']
                assert smoke['core_sha256']==manifest['source_hashes']['core.py']
            manifest['phase_a_total_reservation_quota_hours']=reservation['total_cap_quota_hours']
        manifest['submission_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
        metadata = read_json(folder/'kernel-metadata.json')
        assert subprocess.check_output(['git','show','HEAD:'+str(folder/'kernel-metadata.json')]) == (folder/'kernel-metadata.json').read_bytes(), 'Commit exact kernel metadata before submission'
        assert metadata['is_private'] is True and metadata['id'] == manifest['kernel_ref'] and metadata['id'].startswith(account+'/sc203-c4-')
        gpu = metadata['enable_gpu']
        v33_training = manifest['authority']['phase'] == 'v33-pool-train'
        v33_render = manifest['authority']['phase'] == 'v33-dft0-render'
        if v33_training:
            assert gpu, 'DFT0 training must run on allocated Kaggle GPUs'
        if v33_render:
            assert gpu, 'DFT0 rendering must run on allocated Kaggle GPUs'
        if not gpu:
            active = []
            for other in sorted((root/'outputs/lanes/c4/jobs').glob('*/manifest.json')):
                if other.resolve() == path.resolve():
                    continue
                row = read_json(other)
                if row.get('account') != account or row.get('status') not in ['QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED']:
                    continue
                if read_json(other.with_name('kernel-metadata.json'))['enable_gpu']:
                    continue
                assert row['kernel_ref'].startswith(account+'/sc203-')
                state = refresh_known_status(other)
                if state not in ['COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED']:
                    active.append(dict(kernel_ref=row['kernel_ref'],status=state))
            assert len(active)<5, 'Known SC203 CPU capacity full; retain package for next free slot'
            manifest['capacity_before'] = dict(observed_utc=now(),known_active=active,limit=5,
                scope='known v25 CPU sessions; server remains authoritative')
        if gpu:
            # Refresh known SC203 batch sessions; queued jobs also occupy the
            # observed two-session allowance. Submission is always sequential.
            active=[]
            for other in sorted((root/'outputs/lanes/c4/jobs').glob('*/manifest.json')):
                if other.resolve()==path.resolve():continue
                row=read_json(other)
                if row.get('account')!=account or row.get('status') not in ['QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED']:continue
                other_meta=read_json(other.with_name('kernel-metadata.json'))
                if not other_meta['enable_gpu']:continue
                assert row['kernel_ref'].startswith(account+'/sc203-')
                state=refresh_known_status(other)
                if state not in ['COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED']:
                    active.append(dict(kernel_ref=row['kernel_ref'],status=state))
            assert len(active)<2, 'Known SC203 GPU capacity full, including queued sessions; do not duplicate or migrate'
            manifest['capacity_before']=dict(observed_utc=now(),known_active=active,limit=2,
                scope='v25 SC203 manifests refreshed; server remains authoritative for other sessions')
            fresh = quota(api); manifest['quota_before'] = dict(observed_utc=now(), **fresh)
            # Kaggle quota is session time; a dual-T4 session uses two GPU-hours
            # per quota-hour. Keep the two units explicit.
            manifest['forecast_quota_hours'] = manifest['timeout_s']/3600
            manifest['gpu_count'] = 2
            assert fresh['available_hours'] > 0, 'No actual Kaggle quota available'
        from kagglesdk.kernels.types.kernels_api_service import ApiSaveKernelRequest, ApiGetKernelRequest
        request = ApiSaveKernelRequest(); request.slug = metadata['id']; request.new_title = metadata['title']
        request.text = source; request.language = 'python'; request.kernel_type = 'script'
        request.is_private = True; request.enable_gpu = gpu; request.enable_tpu = False
        request.enable_internet = metadata['enable_internet']
        if gpu:
            request.machine_shape = 'NvidiaTeslaT4'
        request.docker_image = IMAGE; request.docker_image_pinning_type = 'original'
        if v33_training:
            from src.lanes.c4.baselines.v33_training import session_timeout
            runtime_limit = session_timeout(manifest, fresh['available_hours'])
            manifest['requested_session_timeout_s'] = runtime_limit
            manifest['session_limit_basis'] = 'v33 matched recipe; full requested duration times both allocated T4s'
        elif v33_render:
            from src.lanes.c4.baselines.v33_render_contract import render_session_timeout
            runtime_limit = render_session_timeout(manifest, fresh['available_hours'])
            manifest['requested_session_timeout_s'] = runtime_limit
            manifest['session_limit_basis'] = 'Fixed full-E2 DEV_FIT render; one pass on 28 pairs, no strength sweep'
        elif (root/'docs/v25/REQUEST_v25j_FOCUS.md').exists():
            # Existing timeout_s remains historical forecast metadata. New
            # sessions use only the platform ceiling and actual available quota.
            runtime_limit=min(43200,int(fresh['available_hours']*3600)) if gpu else 43200
            assert runtime_limit>0
            manifest['requested_session_timeout_s']=runtime_limit
            manifest['session_limit_basis']='Kaggle platform ceiling / actual quota; no project cap'
            manifest['project_quota_cap']=None
        else:
            runtime_limit=manifest['timeout_s']
        request.session_timeout_seconds = runtime_limit
        request.dataset_data_sources = metadata['dataset_sources']; request.kernel_data_sources = metadata['kernel_sources']
        request.competition_data_sources = []
        # Reconcile the exact ref immediately before every save. A PREPARED
        # local manifest is never evidence that Kaggle has no existing version.
        admission_stage('exact_ref_reconciliation')
        existing, absence_proof = exact_ref_before_submit(account, manifest['kernel_ref'])
        manifest['exact_ref_pre_submit'] = dict(observed_utc=now(),
            kernel_ref=manifest['kernel_ref'], **absence_proof,
            read_only=True)
        if existing is not None:
            get = ApiGetKernelRequest()
            get.user_name, get.kernel_slug = manifest['kernel_ref'].split('/')
            with api.build_kaggle_client() as client:
                remote = client.kernels.kernels_api_client.get_kernel(get)
            assert remote.metadata.is_private, 'Existing kernel must remain private'
            assert hashlib.sha256(remote.blob.source.encode()).hexdigest() == manifest['script_sha256'], 'Existing ref has different code; no submission'
            manifest['status'] = existing
            manifest['version'] = remote.metadata.current_version_number
            manifest['kernel_id'] = remote.metadata.id
            manifest['last_checked_utc'] = now()
            manifest['private_verified'] = True
            manifest['submission_skipped_existing_ref'] = True
            write(path, manifest)
            print(json.dumps(dict(event='EXISTING_KERNEL_RECONCILED',
                kernel_ref=manifest['kernel_ref'], status=existing)), flush=True)
            return
        from live_capacity_c4 import live_capacity
        admission_stage('input_access')
        manifest['input_access'] = ensure_inputs(account, kernels=metadata['kernel_sources'], datasets=metadata['dataset_sources'])
        for pin in manifest.get('kernel_source_pins', []):
            observed = [r for r in manifest['input_access'] if r['kind'] == 'kernel' and r['ref'] == pin['ref']]
            assert len(observed) == 1 and all(observed[0].get(k) == v for k, v in pin.items()), 'Mounted kernel source/version changed'
        admission_stage('final_package_and_science_guards')
        pre_submit(root, folder, manifest)
        admission_stage('full_live_capacity_final')
        # One complete scan after mount checks is the authoritative fresh scan.
        # Avoid a redundant earlier scan that doubled requests and induced429.
        manifest['live_capacity_before'] = live_capacity(account, api)
        assert manifest['live_capacity_before']['gpu' if gpu else 'cpu'] < (2 if gpu else 5), 'Live account capacity full'
        if gpu:
            admission_stage('fresh_gpu_quota')
            fresh = quota(api)
            assert fresh['available_hours'] > 0, 'No actual Kaggle quota available'
            manifest['quota_before'] = dict(observed_utc=now(), **fresh)
            if v33_training:
                request.session_timeout_seconds = session_timeout(manifest, fresh['available_hours'])
            elif v33_render:
                request.session_timeout_seconds = render_session_timeout(manifest, fresh['available_hours'])
            else:
                request.session_timeout_seconds = min(request.session_timeout_seconds, int(fresh['available_hours']*3600))
            assert request.session_timeout_seconds > 0
        admission_stage('fresh_lease')
        lease = c4_guard(account, manifest['kernel_ref'])
        manifest['account_lease_version'] = lease['version']
        if v33_training:
            from src.lanes.c4.baselines.v33_training import reserve_training
            admission_stage('atomic_v33_training_reservation')
            assert reserve_training(root, path, manifest, fresh['available_hours']) == request.session_timeout_seconds
        else:
            manifest['status'] = 'SUBMITTING'; manifest['start_utc'] = now(); write(path, manifest)
        admission_stage('save_acceptance')
        try:
            with api.build_kaggle_client() as client:
                saved = client.kernels.kernels_api_client.save_kernel(request)
        except Exception as error:
            # Retain the intent and safe diagnostics; acceptance is unknown.
            # Never retry a save automatically or expose request URLs/headers.
            response = getattr(error, 'response', None)
            manifest['submission_error'] = dict(observed_utc=now(),
                exception_type=type(error).__name__,
                http_status=getattr(response, 'status_code', None),
                acceptance='UNKNOWN',automatic_retry=False)
            write(path, manifest)
            raise RuntimeError('Save acceptance unknown; inspect manifest.submission_error') from None
        admission_stage('save_response_and_readback')
        manifest['kernel_ref'] = (saved.ref or metadata['id']).removeprefix('/code/')
        manifest['version'] = saved.version_number; manifest['kernel_id'] = saved.kernel_id
        if saved.error or saved.invalid_kernel_sources or saved.invalid_dataset_sources:
            manifest['status'] = 'SUBMISSION_REJECTED'
            manifest['failure_cause'] = dict(error=saved.error,
                invalid_kernels=list(saved.invalid_kernel_sources), invalid_datasets=list(saved.invalid_dataset_sources))
            write(path,manifest); print(json.dumps(manifest['failure_cause'])); return
        manifest['status'] = 'SUBMITTED'; write(path,manifest)
        get = ApiGetKernelRequest(); get.user_name,get.kernel_slug = manifest['kernel_ref'].split('/')
        with api.build_kaggle_client() as client:
            remote = client.kernels.kernels_api_client.get_kernel(get)
        assert remote.metadata.is_private and remote.metadata.enable_gpu == gpu
        assert remote.metadata.docker_image == IMAGE
        if gpu:
            assert remote.metadata.machine_shape == 'NvidiaTeslaT4'
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest() == manifest['script_sha256']
        manifest['private_verified'] = True; write(path,manifest)
    else:
        status = read_status(account,manifest['kernel_ref'])
        manifest['status'] = status; manifest['last_checked_utc'] = now()
        if action == 'collect':
            assert status in ['COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'], 'Collect only terminal output'
            collecting_blend = frozen_blend_job(manifest) and status == 'COMPLETE'
            if collecting_blend:
                from ext_blend_job_v35 import versioned_output
                admission_stage('frozen_blend_collection_identity')
                reconcile_kernel_identity(api, manifest)
                admission_stage('frozen_blend_output')
            if read_json(folder/'kernel-metadata.json')['enable_gpu']:
                manifest['quota_after'] = dict(observed_utc=now(), **quota(api))
                if manifest.get('quota_before'):
                    manifest['account_quota_used_delta_hours'] = (
                        manifest['quota_after']['used_hours'] - manifest['quota_before']['used_hours'])
                    manifest['quota_delta_scope'] = 'account; may include concurrent jobs, not attributable to this job alone'
            import requests
            from requests.adapters import HTTPAdapter
            from urllib3.util.retry import Retry
            session = requests.Session()
            session.mount('https://', HTTPAdapter(max_retries=Retry(total=3, connect=3, read=3,
                backoff_factor=1, status_forcelist=[408,429,500,502,503,504], allowed_methods=['GET'])))
            outputs, logs, remote_only = [], [], []
            for page in output_pages(api,manifest['kernel_ref']):
                logs.append(page.log or '')
                for entry in page.files:
                    rel = Path(entry.file_name)
                    assert not rel.is_absolute() and '..' not in rel.parts
                    if manifest.get('collect_paths') and rel.as_posix() not in manifest['collect_paths']:
                        continue
                    # Audio remains private on Kaggle; small science tables/logs only.
                    # Per-stem cache records stay remote; per_source.jsonl has their hashes.
                    if 'stems' in rel.parts:
                        continue
                    allowed_suffix=rel.suffix in ['.json','.jsonl','.csv','.txt','.log']
                    allowed_extra=rel.as_posix() in manifest.get('collect_extra_paths',[]) and rel.suffix=='.png'
                    if not (allowed_suffix or allowed_extra) or rel.parts[0] not in manifest.get('collect_roots',['t0','offline-bootstrap','runtime-lock.json','t0-unit-tests.log']):
                        continue
                    try:
                        # Keep only small metadata on the Mac. Larger diagnostic
                        # tables remain on Kaggle; stream their transport hash
                        # with bounded memory instead of aborting the collection.
                        digest = hashlib.sha256(); size = 0; payload = bytearray()
                        if collecting_blend:
                            download = versioned_output(api, manifest['kernel_ref'], manifest['version'], rel.as_posix())
                        else:
                            download = session.get(entry.url, timeout=60, stream=True)
                        with download as response:
                            response.raise_for_status()
                            for chunk in response.iter_content(chunk_size=262144):
                                digest.update(chunk); size += len(chunk)
                                if size < 5_000_000:
                                    payload.extend(chunk)
                                else:
                                    payload.clear()
                    except requests.RequestException as error:
                        raise RuntimeError('Metadata collection failed for '+str(rel)+': '+type(error).__name__) from None
                    if size >= 5_000_000:
                        remote_only.append(dict(path=rel.as_posix(),kernel_ref=manifest['kernel_ref'],
                            bytes=size,sha256=digest.hexdigest(),reason='metadata_at_or_above_5MB_kept_on_Kaggle'))
                        continue
                    dest = folder/'collected'/rel; dest.parent.mkdir(parents=True,exist_ok=True)
                    data=bytes(payload); transport=None
                    if rel.suffix in ['.log','.txt']:
                        normalized=portable_log(data.decode('utf-8')).encode()
                        if normalized!=data:
                            transport=dict(bytes=size,sha256=digest.hexdigest(),
                                normalization='Ephemeral absolute runtime prefixes replaced with portable root labels',
                                original_preserved='Exact private Kaggle output version')
                            data=normalized
                    dest.write_bytes(data)
                    output=dict(path=str(dest),bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
                    if transport:output['transport_original']=transport
                    outputs.append(output)
            # Kernel logs do not contain credentials; keep only worker output, no signed URLs.
            log = '\n'.join(logs)
            import re
            log = re.sub(r'https?://\S+', '[URL]', log)
            log = portable_log(log)
            encoded_log = log.encode()
            manifest['remote_log'] = dict(kernel_ref=manifest['kernel_ref'],bytes=len(encoded_log),
                sha256=hashlib.sha256(encoded_log).hexdigest(),normalization='URLs redacted; ephemeral runtime prefixes portable; output-page logs joined by newline')
            if len(encoded_log) < 5_000_000:
                (folder/'kernel.log').write_text(log)
            else:
                # Full evidence stays in the private kernel; preserve its hash
                # and a bounded diagnostic excerpt, never commit a huge log.
                (folder/'kernel-excerpt.log').write_text(log[:20000]+'\n[... full private log: see manifest.remote_log ...]\n'+log[-20000:])
            manifest['outputs'] = outputs; manifest['remote_only_outputs'] = remote_only; manifest['end_utc'] = now()
            result_path = folder/'collected'/manifest.get('result_path','t0/result.json')
            if result_path.exists():
                result = read_json(result_path)
                wall_s = result.get('wall_s')
                manifest['gpu_hours'] = result.get('gpu_h')
                if read_json(folder/'kernel-metadata.json')['enable_gpu'] and manifest['gpu_hours'] is None:
                    manifest['gpu_hours_note'] = 'Unknown unless worker reports attributable GPU-hours; quota delta is account-wide'
                if not read_json(folder/'kernel-metadata.json')['enable_gpu']:
                    manifest['cpu_hours'] = wall_s/3600 if wall_s is not None else None
                    manifest['gpu_hours'] = 0
                if wall_s is None:
                    manifest['runtime_missing_reason'] = 'Worker result does not report wall_s; runtime remains unknown'
                passed = status == 'COMPLETE' and result['status'].startswith('COMPLETE') and result.get('all_pass', True)
                manifest['failure_cause'] = None if passed else 'See worker JSON and kernel.log'
            elif status in ['ERROR','CANCELLED','CANCEL_ACKNOWLEDGED']:
                manifest['failure_cause'] = 'No worker result; inspect kernel.log before retry'
            if manifest.get('authority',{}).get('phase')=='v35-d3':
                from d3_panel_v35 import hand_off_completed_render
                hand_off_completed_render(folder,manifest)
            if collecting_blend:
                from ext_blend_job_v35 import deliver
                admission_stage('frozen_blend_handoff')
                deliver(folder, manifest)
        write(path,manifest)
    print(json.dumps({k:manifest.get(k) for k in ['kernel_ref','status','private_verified','quota_before','failure_cause']}),flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        # Never persist exception text, URLs, headers, credentials or request bodies.
        response = getattr(error, 'response', None)
        detail = dict(event='C4_JOB_ERROR', utc=now(), stage=ADMISSION_STAGE,
            exception_type=type(error).__name__, http_status=getattr(response, 'status_code', None),
            automatic_save_retry=False)
        if len(sys.argv)==3 and sys.argv[1]=='submit':
            try:
                folder=job_folder(Path(__file__).resolve().parents[3], Path(sys.argv[2]))
                row=read_json(folder/'manifest.json')
                detail.update(kernel_ref=row['kernel_ref'], manifest_status=row['status'],
                    save_may_have_occurred=ADMISSION_STAGE in {'save_acceptance','save_response_and_readback'})
                import fcntl
                with (folder/'admission-errors.jsonl').open('a') as stream:
                    fcntl.flock(stream,fcntl.LOCK_EX)
                    stream.write(json.dumps(detail,sort_keys=True)+'\n');stream.flush()
            except Exception:
                pass
        print(json.dumps(detail),file=sys.stderr,flush=True)
        raise SystemExit(1) from None
