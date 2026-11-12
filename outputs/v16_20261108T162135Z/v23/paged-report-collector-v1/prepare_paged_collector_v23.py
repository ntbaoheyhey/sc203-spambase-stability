"""Use the SDK's larger page size for JSON-only original-output collection."""
import json
from pathlib import Path
import py_compile
import shutil
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, sha, utc

documents = reenter()
source = Path('.qa/v21/scripts/collect_f0_reports_v23.py')
target = Path('.qa/v21/scripts/collect_f0_reports_paged_v23.py')
dest = Path('outputs/v16_20261108T162135Z/v23/paged-report-collector-v1')
assert not dest.exists() and not target.exists()
progress('PRE-STEP v23/original metadata pagination: authority=fix-1/W.4/W.6; duplicate check=existing collectors remain unchanged, new transport variant absent; account=none/GPU=0. Installed SDK exposes page_size; raise only listing page size for future original JSON collections, preserving all status/version/hash/seal checks and byte caps. No metric, model, test or remote call.')
text = source.read_text()
needle = '        req = ApiListKernelSessionOutputRequest()\n'
assert text.count(needle) == 1
target.write_text(text.replace(needle, needle + '        req.page_size = 1000\n'))
py_compile.compile(str(target), doraise=True)
dest.mkdir(parents=True)
shutil.copyfile(source, dest / 'original.py')
shutil.copyfile(target, dest / target.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), status='PREPARED_LARGER_METADATA_PAGES', documents=documents, original_sha256=sha(source), revised_sha256=sha(target), change='ApiListKernelSessionOutputRequest.page_size=1000', remote_calls=0, metric_calls=0, tests=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
checkpoint('v23 shorten original report pagination', 'Collect outstanding terminal renders on independent approved accounts, dispatch only their absent score owners; preserve the active original finite collector and all seals.', [dest])
print(json.dumps(record), flush=True)
