"""Create the private W.2 dataset entirely on Kaggle from the original replay."""
import hashlib
import json
import os
import re
from pathlib import Path, PurePosixPath
import time
import tarfile
from urllib.parse import urlsplit


class W2Guard(ValueError):
    """Only static, credential-free guard diagnostics are reportable."""


def require(ok, message):
    if not ok:
        raise W2Guard(message)


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def relative(root, name):
    p = PurePosixPath(name)
    require(not p.is_absolute() and p.parts and '..' not in p.parts, 'Unsafe relative member')
    target = Path(root).joinpath(*p.parts)
    require(target.is_file() and not target.is_symlink(), 'Missing or linked member')
    require(target.resolve().is_relative_to(Path(root).resolve()), 'Member outside input')
    current = Path(root)
    require(not current.is_symlink(), 'Linked input root')
    for part in p.parts:
        current = current / part
        require(not current.is_symlink(), 'Linked member path')
    return target


def original_replay(input_root, owner_ref, pin):
    require(re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_-]+', owner_ref) is not None,
            'Invalid bound original notebook owner')
    target = relative(input_root, 'notebooks/' + owner_ref + '/f0-sampler-replay/result.json')
    require(target.stat().st_size == pin['bytes'] and sha(target) == pin['sha256'],
            'Original sampler result bytes differ')
    return target, json.loads(target.read_text())


def member_pins(manifest):
    require(manifest['status'] == 'PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC', 'Wrong preparation status')
    require(manifest['official_split'] == 'train', 'Official train only')
    require(manifest['new_encodings'] == manifest['metric_calls'] == manifest['model_calls'] == 0,
            'Original no-model preparation required')
    cfg = manifest['training']
    require(cfg['seed'] == 20261111 and cfg['max_steps'] == 77 and cfg['batch_size'] == 4
            and cfg['latent_window'] == 64, 'Original schedule changed')
    windows = manifest['window_records']
    require(len(windows) == 308, 'Incomplete original windows')
    expected = {(step, index) for step in range(1, 78) for index in range(4)}
    require({(w['identity']['step'], w['identity']['index']) for w in windows} == expected,
            'Duplicate or missing window coordinates')
    pins = []
    for w in windows:
        require(set(w['files']) == {'X', 'C', 'EC'}, 'Window file set changed')
        pins.extend(w['files'].values())
    require(len(manifest['full_ec']) == 570 and len({r['source_id'] for r in manifest['full_ec']}) == 570,
            'Complete original EC required')
    pins.extend(manifest['full_ec'])
    require(len({p['path'] for p in pins}) == len(pins), 'Duplicate prepared member')
    return pins


def main(spec):
    started = time.monotonic()
    out = Path('prepared-dataset-v23')
    out.mkdir(exist_ok=False)
    stage = 'verify_worker_sources'

    def write(name, data):
        with (out / name).open('x') as stream:
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def headroom():
        require(not Path('STOP').exists(), 'Root STOP')
        require(time.monotonic() - started < spec['deadline_seconds'], 'Session envelope exhausted')

    try:
        for name, digest in spec['source_hashes'].items():
            require(sha(name) == digest, 'Worker source changed')
        stage = 'resolve_pinned_original_notebook'
        path, replay = original_replay('/kaggle/input', spec['original_kernel']['ref'], spec['replay_pin'])
        stage = 'verify_original_replay'
        require(replay['source_hashes'] == spec['original_source_hashes'], 'Original sampler sources differ')
        require(replay['status'] == 'PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY' and replay['tests'] == 9
                and replay['violations'] == [] and replay['hop'] == 2048 and replay['seed'] == 20261111,
                'W.1 must pass before dataset creation')
        require(replay['arms']['FGD'] == replay['arms']['DFT']
                and replay['arms']['FGD']['steps'] == 77 and replay['arms']['FGD']['windows'] == 308,
                'Matched complete replay required')
        require(replay['original_submission_pins'] == spec['original_submission_pins'], 'Original identity differs')
        mount = path.parent.parent
        prepared_manifest = relative(mount, replay['prepared_manifest']['path'])
        require(sha(prepared_manifest) == replay['prepared_manifest']['sha256'], 'Original manifest hash differs')
        prepared = prepared_manifest.parent
        manifest = json.loads(prepared_manifest.read_text())
        require(manifest['original_manifest'] == spec['train_manifest']
                and manifest['original_cache'] == spec['train_cache'] and manifest['sigma'] == spec['sigma'],
                'Original training bindings differ')
        pins = member_pins(manifest)
        sigma = relative(prepared, 'sigma.json')
        require(sha(sigma) == spec['sigma']['sha256'], 'Original sigma differs')
        pins += [dict(path='sigma.json', sha256=sha(sigma), size=sigma.stat().st_size),
                 dict(path='manifest.json', sha256=sha(prepared_manifest), size=prepared_manifest.stat().st_size)]
        require(sum(p['size'] for p in pins) == replay['prepared_files_bytes'], 'Prepared byte inventory differs')
        require({str(p.relative_to(prepared)) for p in prepared.rglob('*') if p.is_file()}
                == {p['path'] for p in pins}, 'Unexpected or missing prepared files')
        write('source-receipt.json', dict(status='PASS_ORIGINAL_REPLAY_AND_MEMBER_INVENTORY',
              original_kernel=spec['original_kernel'], replay_sha256=sha(path), replay=replay,
              original_manifest_sha256=sha(prepared_manifest), files=len(pins), bytes=sum(p['size'] for p in pins),
              model_calls=0, metric_calls=0, training_steps=0, local_mac_audio_bytes=0))
        stage = 'package_original_bytes'
        archive = out / 'prepared-f0.bin'
        with tarfile.open(archive, 'x', format=tarfile.PAX_FORMAT) as tar:
            for pin in sorted(pins, key=lambda p: p['path']):
                headroom()
                source = relative(prepared, pin['path'])
                require(source.stat().st_size == pin['size'] and sha(source) == pin['sha256'],
                        'Original member hash mismatch')
                info = tarfile.TarInfo(pin['path'])
                info.size, info.mode, info.mtime = pin['size'], 0o644, 0
                with source.open('rb') as stream:
                    tar.addfile(info, stream)
        package = dict(status='VERIFIED_ORIGINAL_F0_ARCHIVE', original_kernel=spec['original_kernel'],
                       replay_sha256=sha(path), original_manifest=spec['train_manifest'],
                       original_cache=spec['train_cache'], sigma=spec['sigma'], files=pins,
                       archive=dict(name=archive.name, sha256=sha(archive), size=archive.stat().st_size),
                       official_split='train', scope=manifest['scope'], model_calls=0, metric_calls=0)
        write('package-manifest.json', package)
        # Credentials remain inside the platform's session credential file.
        # No default credentials, exported profile token, token logging or fallback.
        stage = 'verify_native_session_identity'
        require(os.environ.get('KAGGLE_KERNEL_RUN_TYPE'), 'Kaggle session required')
        token_file = os.environ.get('KAGGLE_API_V1_TOKEN')
        require(token_file and Path(token_file).is_file(), 'Native scoped Kaggle token unavailable')
        from sonic_panel.kaggle_accounts import authenticate
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest, ApiCreateDatasetRequest, ApiDatasetNewFile
        from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
        import requests
        api = authenticate(spec['account'])
        api.with_retry = lambda fn, *args, **kwargs: fn
        username = api.config_values[api.CONFIG_NAME_USER]
        require(username == spec['account'], 'Native SC203 identity mismatch')
        with api.build_kaggle_client() as client:
            dataset_owner, dataset_slug = spec['dataset'].split('/')
            require(dataset_owner == spec['account'] == 'lquangnhtt', 'Expected SC203 owner only')
            # GetDataset returns 403 for some absent private refs. A 403 alone
            # is not absence; require a complete authenticated owner inventory.
            from kagglesdk.datasets.types.dataset_api_service import ApiListDatasetsRequest
            complete = False
            for page in range(1, 21):
                listing = api.dataset_list(mine=True, page=page)
                require(all(item.ref != spec['dataset'] for item in listing),
                        'Existing dataset requires read-only reconciliation; never recreate')
                if not listing:
                    complete = True
                    break
            require(complete, 'Incomplete owner inventory; dataset absence unknown')
            dq = ApiGetDatasetRequest()
            dq.owner_slug, dq.dataset_slug = dataset_owner, dataset_slug
            write('creation-intent.json', dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  dataset=spec['dataset'], private=True, single_create=True,
                  package_manifest_sha256=sha(out / 'package-manifest.json'), account=username))
            uploaded = []
            for source in (archive, out / 'package-manifest.json'):
                headroom()
                stage = 'upload_' + source.name
                uq = ApiStartBlobUploadRequest()
                uq.type, uq.name = ApiBlobType.DATASET, source.name
                uq.content_length, uq.last_modified_epoch_seconds = source.stat().st_size, 0
                blob = client.blobs.blob_api_client.start_blob_upload(uq)
                parsed = urlsplit(blob.create_url)
                require(parsed.scheme == 'https' and parsed.hostname and
                        (parsed.hostname.endswith(('.googleapis.com', '.googleusercontent.com', '.kaggleusercontent.com'))
                         or parsed.hostname in {'www.kaggle.com', 'api.kaggle.com', 'kaggle.com', 'www.kaggleusercontent.com'}),
                        'Unapproved upload storage host')
                with source.open('rb') as stream, requests.Session() as http:
                    response = http.put(blob.create_url, data=stream,
                                        headers={'Content-Length': str(source.stat().st_size)}, timeout=(30, 1800))
                require(response.status_code in (200, 201), 'Scoped upload failed')
                item = ApiDatasetNewFile()
                item.token = blob.token
                uploaded.append(item)
                write('uploaded-' + source.name + '.json', dict(name=source.name, size=source.stat().st_size,
                      sha256=sha(source), http_status=response.status_code))
            stage = 'create_private_dataset_once'
            cq = ApiCreateDatasetRequest()
            cq.owner_slug, cq.slug = dataset_owner, dataset_slug
            cq.title, cq.is_private, cq.license_name = spec['title'], True, 'other'
            cq.description = 'Private SC203 exact F0 windows, original clean latents and sigma. Official train only; original licenses and receipts retained.'
            cq.category_ids, cq.files = [], uploaded
            created = client.datasets.dataset_api_client.create_dataset(cq)
            require(not created.error and created.ref.removeprefix('/datasets/') == spec['dataset'], 'Dataset create response differs')
            write('created.json', dict(status='CREATED_PRIVATE_DATASET_PENDING_MOUNT_VERIFICATION',
                  ref=created.ref, platform_status=created.status, package_manifest_sha256=sha(out / 'package-manifest.json')))
            meta = client.datasets.dataset_api_client.get_dataset(dq)
            require(meta.is_private and meta.ref == spec['dataset'], 'Private dataset readback differs')
            result = dict(status='PASS_PRIVATE_PREPARED_DATASET_CREATED', dataset=spec['dataset'],
                          dataset_id=meta.id, version=meta.current_version_number, private=True,
                          account=username, source=spec['original_kernel'],
                          package_manifest_sha256=sha(out / 'package-manifest.json'), archive=package['archive'],
                          member_count=len(pins), member_bytes=sum(p['size'] for p in pins),
                          mounted_verification_required=True, model_calls=0, metric_calls=0, training_steps=0,
                          gpu_hours=0, local_mac_audio_bytes=0, session_wall_seconds=time.monotonic() - started)
        write('result.json', result)
        print(json.dumps(dict(status=result['status'], dataset=result['dataset'], version=result['version'])), flush=True)
    except BaseException as exc:
        # Exception text/tracebacks can contain signed URLs; retain only safe type/stage.
        write('failure.json', dict(status='PARKED_PRIVATE_DATASET_CREATION', stage=stage,
              error_type=type(exc).__name__, model_calls=0, metric_calls=0, training_steps=0,
              guard=str(exc) if isinstance(exc, W2Guard) else None,
              gpu_hours=0, local_mac_audio_bytes=0, session_wall_seconds=time.monotonic() - started))
        print(json.dumps(dict(status='PARKED_PRIVATE_DATASET_CREATION', stage=stage, error_type=type(exc).__name__)), flush=True)
        raise SystemExit(2) from None
