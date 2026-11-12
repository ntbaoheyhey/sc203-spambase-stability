"""Read one original output page per active owner; never download or rerun."""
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
dest = base / 'v23/active-output-page-observations' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
names = ('dft-f0-gate-v23', 'fgd-f0-gate-v23',
         'blend-score-owner-12-certified-v23', 'blend-score-owner-13-certified-v23')
progress('PRE-STEP v23/original active output-page diagnosis: authority=5b/5e/W.6; '
         'duplicate check=immutable original gate/scorer identities; account=sirvesta128/CPU/GPU=0. '
         'One read-only output page per original owner to distinguish unavailable live-stream logs '
         'from observed worker progress. No audio, score, job, statistics or interruption.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
import requests

original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (15, 30)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
rows = []
try:
    for name in names:
        folder = base / 'v20b' / name
        identity, spec = read(folder / 'submission.json'), read(folder / 'spec.json')
        for path in (folder / 'submission.json', folder / 'spec.json'):
            assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        assert identity['version'] == 1 and spec['account'] == 'sirvesta128' and not spec['gpu']
        ref = identity['ref'].removeprefix('/code/')
        assert ref.split('/')[0] == spec['account']
        assert not Path('STOP').exists()
        session = None
        item = dict(job=name, ref=ref, identity_sha256=sha(folder / 'submission.json'))
        try:
            session = Session(spec['account'], dest / name / 'transport',
                              {'ListKernelSessionOutput'}, read_only_account_lock=True)
            request = ApiListKernelSessionOutputRequest()
            request.user_name, request.kernel_slug = ref.split('/')
            with session.api.build_kaggle_client() as client:
                output = client.kernels.kernels_api_client.list_kernel_session_output(request)
            log = redact(output.log or '').replace(str(Path.home()), '<HOME>')
            log_path = dest / name / 'output.redacted.log'
            log_path.write_text(log)
            item.update(status='READ_ORIGINAL_OUTPUT_PAGE', files=[entry.file_name for entry in output.files],
                        more_pages=bool(output.next_page_token), log_bytes=log_path.stat().st_size,
                        log_sha256=sha(log_path), log_tail=log.splitlines()[-10:])
        except Exception as exc:
            item.update(status='READ_UNAVAILABLE', error_type=type(exc).__name__,
                        message=redact(str(exc)).replace(str(Path.home()), '<HOME>')[:800])
        finally:
            if session:
                session.close()
        rows.append(item)
        print(json.dumps(item), flush=True)
finally:
    requests.adapters.HTTPAdapter.send = original_send
record = dict(utc=utc(), documents=documents, observations=rows, downloads=0,
              metric_calls=0, statistical_calls=0, new_jobs=0, interrupted_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/original output-page observations retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 diagnose original active report output availability',
           'Preserve active original gates and the two remaining Pareto owners; collect terminal reports '
           'and finish exact raw-seal exports. No duplicate gate or score is permitted.', [dest])
