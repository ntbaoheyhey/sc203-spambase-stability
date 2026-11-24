"""One metadata page per existing gate; preserve running jobs without downloads."""
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/gate-output-observation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/original gate output-stage observation: authority=5b/5e/W.6; '
         'duplicate check=original immutable gate identities and no scientific requests; '
         'account=sirvesta128/GPU=0. Empty live streams do not establish a stall; read one metadata '
         'output page per original gate, without fetching any output URL or changing jobs.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from common import redact
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
import requests
send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
rows = []
session = None
try:
    session = Session('sirvesta128', dest / 'transport',
                      {'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
    with session.api.build_kaggle_client() as client:
        for name in ('dft-f0-gate-v23', 'fgd-f0-gate-v23'):
            folder = base / 'v20b' / name
            spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
            assert spec['account'] == 'sirvesta128' and not spec['gpu']
            assert identity['version'] == 1 and identity['ref'].removeprefix('/code/') == spec['ref']
            row = dict(job=name, original_identity=identity, utc=utc())
            try:
                status = session.api.kernels_status(spec['ref'])
                row['status'] = status.status.name
                request = ApiListKernelSessionOutputRequest()
                request.user_name, request.kernel_slug = spec['ref'].split('/')
                result = client.kernels.kernels_api_client.list_kernel_session_output(request)
                log = redact(result.log or '').replace(str(Path.home()), '<HOME>')
                (dest / (name + '.redacted.log')).write_text(log)
                row.update(listing_pages=1, filenames=[f.file_name for f in result.files],
                           more_pages=bool(result.next_page_token), log_bytes=len(log.encode()))
            except BaseException as exc:
                row.update(observation='UNAVAILABLE_PRESERVE_ACTIVE_OWNER',
                           error_type=type(exc).__name__, message=redact(str(exc)),
                           http_status=getattr(exc, 'status', None))
            rows.append(row)
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = send
record = dict(utc=utc(), documents=docs, observations=rows, output_file_downloads=0,
              scientific_calls=0, gpu_hours=0, jobs_submitted=0, jobs_interrupted=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original gate output-stage observation preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 inspect original gate output stage',
    'Collect original mount probe and gate reports once terminal; never restart running gates or repeat sealed scores.', [dest])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), observations=rows)), flush=True)
