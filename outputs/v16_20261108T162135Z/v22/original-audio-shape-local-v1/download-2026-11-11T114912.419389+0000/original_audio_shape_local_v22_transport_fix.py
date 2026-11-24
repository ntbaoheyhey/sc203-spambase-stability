"""Minimal original-output transfer after Kaggle rejected an ERROR-owner mount."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

BASE = Path('outputs/v16_20261108T162135Z/v20b')
ORIGINAL = BASE / 'train-audio-p04-v22'
DEST = BASE.parent / 'v22/original-audio-shape-local-v1'
LOCAL = Path('.qa/v21/original-audio-shape-local-v1')


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path), sha256=sha(path))


def prepare():
    reenter()
    assert not DEST.exists()
    rejected = pin(BASE / 'audio-shape-v22/submission.json')
    saved = read(rejected['path'])
    original = read(pin(ORIGINAL / 'submission.json')['path'])
    assert saved['kernel_id'] and saved['invalid_kernels'] == [original['ref'].removeprefix('/code/')]
    assert read(ORIGINAL / 'metadata-collection.json')['status'] == 'ERROR'
    shard_receipt = pin(ORIGINAL / 'collected/train-audio-owner/verified-shards/00079-attempt-1.verified.json')
    receipt = read(shard_receipt['path'])
    inputs = read(pin(ORIGINAL / 'inputs.json')['path'])
    expected = read(pin(inputs['cache']['expected_lfs']['path'])['path'])
    stored, = [p for p in expected['files'] if p['path'] == receipt['shard']]
    assert stored['expected_sha256'] == receipt['sha256'] and stored['size'] == receipt['size']
    assert stored['whole_shard_download_allowed'] and set(stored['stored_shard_official_rows']) == {'train'}
    assert shutil.disk_usage('.').free - 3 * receipt['size'] > 50_000_000_000
    progress('PRE-STEP v22/minimal original-output diagnosis: authority=amendment-1/2, v22 5c/5e; duplicate check=original p04 output and immutable LFS receipt, no local transfer receipt; account=lquangnhtt/GPU=0. Kaggle created diagnostic identity but rejected the ERROR-owner input; preserve that kernel, never resubmit. User-visible size announced: 274926853 bytes. Only the failing original pure-train shard is necessary; no new HF/test audio, model or metrics.')
    DEST.mkdir(parents=True, exist_ok=False)
    value = dict(utc=utc(), status='PINNED_MINIMAL_ORIGINAL_OUTPUT_TRANSFER', original_submission=pin(ORIGINAL / 'submission.json'),
                 invalid_mount_submission=rejected, original_shard_receipt=shard_receipt, lfs_manifest=inputs['cache']['expected_lfs'],
                 stored_pin=stored, file_name=receipt['path'], bytes=receipt['size'], sha256=receipt['sha256'],
                 account='lquangnhtt', target=str(LOCAL / '00079-original.parquet'), announced_bytes=274926853,
                 reason='Original ERROR kernel cannot be mounted; one exact original shard permits diagnosis without repeating retrieval/extraction or altering data.',
                 new_hf_audio=0, new_test_audio=0, model_calls=0, metric_calls=0)
    (DEST / 'plan.json').write_text(json.dumps(value, indent=2) + '\n')
    shutil.copyfile(__file__, DEST / Path(__file__).name)
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## ' + value['utc'] + ' — ERROR-owner mount unavailable\n\n- Item: diagnostic SaveKernel returned a real kernel identity and marked the original p04 input invalid; it must not be resubmitted.\n- Evidence: `' + str(rejected['path']) + '` and `' + str(DEST / 'plan.json') + '`.\n- Attempts: one original-mount diagnostic submission; no extraction recovery.\n- Next alternative: download only the announced 274926853-byte original pure-train shard with its existing LFS SHA256, then inspect original FLAC headers locally. No HF replacement, crop or data-integrity waiver.\n- User decision: none for the already-authorized minimal train transfer; any unsupported data change remains parked.\n')
    checkpoint('v22 pin minimal original audio diagnosis transfer', 'Download and hash the announced original train shard once; diagnose original C/X shapes; preserve invalid-mount diagnostic identity and other running jobs.', [DEST, 'docs/v21/BLOCKED.md'])


def download():
    documents = reenter()
    plan = read(pin(DEST / 'plan.json')['path'])
    assert plan['bytes'] == plan['announced_bytes'] == 274926853
    assert not (DEST / 'download.json').exists()
    assert shutil.disk_usage('.').free - 3 * plan['bytes'] > 50_000_000_000
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
    from remote_v20c import Session
    from common import redact
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    # The isolated Kaggle-client environment intentionally has no NumPy.
    # Transport verifies the identical committed LFS size/SHA256 contract using
    # stdlib; the analysis environment repeats verify_stored_shard before use.
    progress('PRE-STEP v22/download exact original failing train shard: authority=amendment-1/2 and committed plan; account=lquangnhtt, GPU=0; absent completed transfer and unchanged expected LFS pin. Size already announced, keep >=50 GB. No automatic network retry; preserve any partial and existing collector.')
    operation = DEST / ('download-' + utc().replace(':', ''))
    operation.mkdir()
    session = None
    record = dict(utc=utc(), plan=pin(DEST / 'plan.json'), reentry_documents=documents, new_hf_audio=0, metric_calls=0, model_calls=0)
    try:
        target = Path(plan['target'])
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            assert not target.with_suffix('.partial').exists(), 'Preserve interrupted transfer; diagnose before reuse'
            session = Session(plan['account'], operation / 'transport', {'ListKernelSessionOutput'}, read_only_account_lock=True)
            request = ApiListKernelSessionOutputRequest()
            request.user_name, request.kernel_slug = read(plan['original_submission']['path'])['ref'].removeprefix('/code/').split('/')
            found = None
            while True:
                with session.api.build_kaggle_client() as client:
                    listing = client.kernels.kernels_api_client.list_kernel_session_output(request)
                hits = [p for p in listing.files if p.file_name == plan['file_name']]
                if hits:
                    assert len(hits) == 1
                    found = hits[0]
                    break
                assert listing.next_page_token, 'Original pinned output absent; no substitute download'
                request.page_token = listing.next_page_token
            parsed = urlsplit(found.url)
            assert parsed.scheme == 'https' and (parsed.hostname == 'www.kaggleusercontent.com' or parsed.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
            session.storage_hosts.add(parsed.hostname)
            with session.requests.Session() as http, http.get(found.url, stream=True) as response:
                assert response.status_code == 200
                with target.with_suffix('.partial').open('xb') as stream:
                    count = 0
                    for block in response.iter_content(1024 * 1024):
                        assert not Path('STOP').exists() and shutil.disk_usage('.').free > 50_000_000_000
                        count += len(block)
                        assert count <= plan['bytes']
                        stream.write(block)
            assert count == plan['bytes']
            target.with_suffix('.partial').rename(target)
        assert target.stat().st_size == plan['stored_pin']['size'] == plan['bytes']
        assert sha(target) == plan['stored_pin']['expected_sha256'] == plan['sha256']
        verified = dict(status='VERIFIED_LFS_BYTES', size=target.stat().st_size,
                        sha256=sha(target), expected_sha256=plan['stored_pin']['expected_sha256'])
        record.update(status='VERIFIED_ORIGINAL_TRAIN_SHARD', file=dict(path=str(target), bytes=target.stat().st_size, sha256=sha(target)), verified=verified)
        (DEST / 'download.json').write_text(json.dumps(record, indent=2) + '\n')
    except BaseException as exc:
        record.update(status='PARKED_ORIGINAL_TRANSFER', error_type=type(exc).__name__, message=redact(str(exc)))
    finally:
        if session:
            session.close()
        (operation / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, operation / Path(__file__).name)
    paths = [operation]
    if (DEST / 'download.json').exists():
        paths.append(DEST / 'download.json')
    progress('RESULT v22/original shard transfer: ' + record['status'] + '; evidence=' + str(operation / 'result.json'))
    checkpoint('v22 collect exact original failing train shard', 'Inspect original FLAC headers and preserved first-seen identity, then record diagnosis before any recovery.', paths)
    print(json.dumps(dict(status=record['status'], receipt=str(operation / 'result.json'))), flush=True)


def analyze():
    reenter()
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf
    from sonic_panel.fgd_contracts import decoded_audio_digest, verify_stored_shard
    from sonic_panel.fgd_train_audio import check_metadata
    transfer = read(pin(DEST / 'download.json')['path'])
    plan = read(DEST / 'plan.json')
    assert transfer['status'] == 'VERIFIED_ORIGINAL_TRAIN_SHARD'
    verify_stored_shard(transfer['file']['path'], plan['stored_pin'])
    assert not (DEST / 'diagnosis.json').exists()
    original = read(ORIGINAL / 'inputs.json')
    manifest = read(original['cache']['manifest']['path'])
    first = read(ORIGINAL / 'collected/train-audio/108700_deg1/first-seen-X.json')
    rows = [r for r in manifest['rows'] if r['source_id'] == first['source_id'] and r['shard'] == plan['stored_pin']['path']]
    progress('PRE-STEP v22/inspect original decoded shapes: authority=amendment-2 and v22 5e; account=none/GPU=0; verified original LFS shard, no new extraction/metrics or replacement first-seen identity. Inspect only frozen train rows; preserve full original bytes.')
    table = pq.read_table(transfer['file']['path'], columns=['id', 'meta', 'input_sr', 'gt_sr', 'input_flac', 'gt_flac'], use_threads=False)
    observed = []
    for row in rows:
        item = table.slice(row['ordinal'], 1).to_pylist()[0]
        check_metadata(item, row)
        record = dict(id=row['id'], source_id=row['source_id'], shard=row['shard'])
        for column, branch in [('input_flac', 'X'), ('gt_flac', 'C')]:
            cell = item[column]
            body = cell['bytes'] if isinstance(cell, dict) else cell
            info = sf.info(io.BytesIO(body))
            wave, rate = sf.read(io.BytesIO(body), dtype='float32', always_2d=True)
            finite = bool(np.isfinite(wave).all())
            decoded = decoded_audio_digest(wave, rate) if rate == 44100 and wave.shape[1] == 2 and finite else None
            record[branch] = dict(frames=info.frames, channels=info.channels, sample_rate=info.samplerate, subtype=info.subtype,
                                  finite=finite, decoded=decoded, original_flac_sha256=hashlib.sha256(body).hexdigest())
            if row['id'] == first['id'] and branch == 'X':
                assert first['decoded'] == decoded and first['original_flac_sha256'] == record[branch]['original_flac_sha256']
        observed.append(record)
    result = dict(utc=utc(), status='ORIGINAL_FLAC_HEADERS_AND_DECODED_IDENTITIES_OBSERVED', transfer=pin(DEST / 'download.json'), rows=observed,
                  libsndfile=sf.__libsndfile_version__, source_changes=0, audio_mutations=0, model_calls=0, metric_calls=0)
    (DEST / 'diagnosis.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    progress('RESULT v22/original audio shape diagnostic: ' + result['status'] + '; evidence=' + str(DEST / 'diagnosis.json'))
    checkpoint('v22 record original train audio shapes', 'Use the observed original shape and hash evidence to determine permitted extraction recovery; do not replace sources or relax provenance.', [DEST / 'diagnosis.json'])
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'download', 'analyze'])
    args = parser.parse_args()
    dict(prepare=prepare, download=download, analyze=analyze)[args.action]()
