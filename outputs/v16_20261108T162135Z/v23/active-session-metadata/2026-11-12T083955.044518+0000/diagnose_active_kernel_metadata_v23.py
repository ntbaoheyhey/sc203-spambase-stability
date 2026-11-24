"""Read original session metadata and one output index without downloading files."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from common import redact

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
names = sys.argv[1:]
assert names and len(set(names)) == len(names)
assert all('/' not in n and n.endswith('-v23') and
           (n.startswith('blend-score-') or '-f0-gate-' in n) for n in names)
dest = base / 'v23/active-session-metadata' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/original active session metadata diagnosis: authority=5b/5e/W.6; duplicate check=committed original identities and read-only metadata/index only; accounts=explicit approved owners/CPU/GPU=0. Investigate empty stream observations without interrupting jobs, downloading audio, submitting or analyzing.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest

rows, paths = [], [dest]
for name in names:
    folder = base / 'v20b' / name
    spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
    assert spec['account'] in {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(folder / 'submission.json')]) == (folder / 'submission.json').read_bytes()
    assert not Path('STOP').exists()
    ref = identity['ref'].removeprefix('/code/')
    owner, slug = ref.split('/')
    assert owner == spec['account'] and identity['version'] == 1
    jobdest = dest / name
    jobdest.mkdir()
    session = Session(owner, jobdest / 'transport', {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
    row = dict(job=name, ref=ref, account=owner, original_identity_sha256=sha(folder / 'submission.json'))
    try:
        session.operation = 'v23_read_original_status_and_failure_message'
        status = session.api.kernels_status(ref)
        row.update(status=status.status.name, failure_message=redact(status.failure_message or ''), utc=utc())
        req = ApiGetKernelRequest()
        req.user_name, req.kernel_slug = owner, slug
        session.operation = 'v23_read_original_kernel_metadata'
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(req)
        meta = kernel.metadata
        assert meta.id == identity['kernel_id'] and meta.is_private and not meta.enable_gpu
        assert meta.current_version_number == identity['version']
        row['metadata'] = dict(id=meta.id, version=meta.current_version_number, private=meta.is_private,
            last_run_time=str(meta.last_run_time), machine_shape=meta.machine_shape,
            kernel_sources=len(meta.kernel_data_sources), dataset_sources=len(meta.dataset_data_sources),
            remote_source_sha256=hashlib.sha256(kernel.blob.source.encode()).hexdigest(),
            submitted_source_sha256=spec['script_sha256'])
        req = ApiListKernelSessionOutputRequest()
        req.user_name, req.kernel_slug, req.page_size = owner, slug, 20
        session.operation = 'v23_read_original_output_index_no_download'
        with session.api.build_kaggle_client() as client:
            listing = client.kernels.kernels_api_client.list_kernel_session_output(req)
        log = redact(listing.log or '').replace(str(Path.home()), '<HOME>')
        (jobdest / 'kernel-index.redacted.log').write_text(log)
        row.update(output_names=[f.file_name for f in listing.files], more_output_pages=bool(listing.next_page_token), log_bytes=len(log.encode()))
    except Exception as error:
        row['read_error_type'] = type(error).__name__
        row['read_error'] = redact(str(error)).replace(str(Path.home()), '<HOME>')[:800]
    finally:
        session.close()
    (jobdest / 'observation.json').write_text(json.dumps(row, indent=2) + '\n')
    rows.append(row)
    print(json.dumps(row), flush=True)
record = dict(utc=utc(), documents=documents, observations=rows, new_jobs=0, metric_calls=0,
              statistical_calls=0, gpu_hours=0, downloaded_audio_bytes=0, interrupted_jobs=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original session metadata and output index observed; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 diagnose original session metadata',
           'Preserve original F0 and frozen Pareto owners; collect complete reports and first-submit only unsubmitted owners with verified free slots. Keep F1/F2 gated.', paths)
