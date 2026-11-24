"""Read back the already-created W.2 dataset; no upload or kernel retry."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b/f0-dataset-r1-v23'
source = folder / 'collected-summary/prepared-dataset-v23'
pins = {}
for path in [folder / 'spec.json', folder / 'inputs.json', folder / 'submission.json',
             folder / 'summary-collection.json', *sorted(source.glob('*.json'))]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
spec = read(folder / 'inputs.json')
created, failure, package = (read(source / name) for name in ('created.json', 'failure.json', 'package-manifest.json'))
assert created['status'] == 'CREATED_PRIVATE_DATASET_PENDING_MOUNT_VERIFICATION'
assert created['platform_status'] == 'Ok'
assert created['ref'].removeprefix('/datasets/') == spec['dataset']
assert created['package_manifest_sha256'] == sha(source / 'package-manifest.json')
assert failure['stage'] == 'create_private_dataset_once' and failure['error_type'] == 'HTTPError'
assert spec['account'] == 'lquangnhtt' and spec['dataset'].startswith(spec['account'] + '/sc203-')
dest = base / 'v23/dataset-created-reconciliation' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/W.2 created-dataset readback: authority=W.2/W.4/W.6 and 5b/5e; duplicate check=original created.json records platform Ok before later HTTPError, immutable version-1 job and collection retained; account=lquangnhtt read-only/quota=0 GPU. Inspect existing private dataset inventory only; no upload, creation retry, metric, model or audio transfer.')
record = dict(utc=utc(), documents=documents, source_pins=pins, dataset=spec['dataset'],
              account=spec['account'], original_creation_acknowledged=True,
              new_jobs=0, new_datasets=0, uploads=0, downloads=0, metric_calls=0, gpu_hours=0,
              disk_free_bytes=shutil.disk_usage('.').free, mounted_verification_required=True)
expected = {package['archive']['name']: package['archive']['size'],
            'package-manifest.json': (source / 'package-manifest.json').stat().st_size}
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from common import redact
import requests
original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
try:
    session = Session(spec['account'], dest / 'transport',
                      {'ListDatasets', 'ListDatasetFiles'}, read_only_account_lock=True)
    matches = []
    for page in range(1, 21):
        rows = session.api.dataset_list(mine=True, page=page)
        matches.extend(dict(ref=row.ref.removeprefix('/datasets/'), id=row.id,
                            private=row.is_private, version=row.current_version_number)
                       for row in rows if row.ref.removeprefix('/datasets/') == spec['dataset'])
        if not rows:
            break
    else:
        raise ValueError('Incomplete authenticated owner inventory')
    record['matches'] = matches
    assert len(matches) == 1 and matches[0]['private'] and matches[0]['version'] == 1
    observed, token, tokens = {}, None, set()
    for _ in range(10):
        listing = session.api.dataset_list_files(spec['dataset'] + '/1', page_token=token)
        for item in listing.dataset_files:
            assert item.name not in observed
            observed[item.name] = item.total_bytes
        if not listing.next_page_token:
            break
        token = listing.next_page_token
        assert token not in tokens
        tokens.add(token)
    else:
        raise ValueError('Incomplete dataset file inventory')
    record['files'] = observed
    assert observed == expected, 'Prepared dataset filenames or sizes differ'
    record['status'] = 'PASS_EXISTING_PRIVATE_W2_DATASET_IDENTITY_AND_INVENTORY'
    record['package_manifest_sha256'] = sha(source / 'package-manifest.json')
    record['archive'] = package['archive']
except Exception as exc:
    record.update(status='PARKED_EXISTING_DATASET_READBACK', error_type=type(exc).__name__,
                  message=redact(str(exc)).replace(str(Path.home()), '<HOME>'))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = original_send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — W.2 creation succeeded before readback error\n\n'
                 '- Item: original recovery returned a successful creation receipt, then HTTPError during immediate metadata readback. Do not recreate the dataset.\n'
                 '- Evidence: `' + str(dest / 'receipt.json') + '`; original created/failure receipts retained.\n'
                 '- Attempts: one original lookup failure and one diagnosed recovery; one creation acknowledged.\n'
                 '- Next: ' + ('run a unique Kaggle CPU verifier of the existing private version and every archive/member hash.'
                               if record['status'].startswith('PASS_') else 'diagnose the read-only inventory; preserve the created resource and continue independent work.') + '\n'
                 '- User decision: none for existing private readback and mounted verification; no gate change.\n')
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — current continuation reconciled\n\n'
                 '| Item | State | Evidence |\n|---|---|---|\n'
                 '| D-0 original work, authorizations, Phase R and metadata/model provenance | DONE | Existing original receipts; no amendment or sealed result repeated. |\n'
                 '| v22 research, validity, fixed train baselines, designs | DONE | Original v21/v22 reports retained. |\n'
                 '| W.1 exact paired sampler | DONE | Original PASS: 77 steps per arm, 308 windows, zero violations; CUDA cause unproved. |\n'
                 '| W.2 private dataset | IN PROGRESS | Creation acknowledged; readback `' + record['status'] + '` in `' + str(dest / 'receipt.json') + '`. Mounted hashes still required. |\n'
                 '| W.2 consumer software | DONE | Original cache-check certificate: 10/10 Kaggle contracts. |\n'
                 '| W.3 research / outline / encoder-X contracts | DONE for preparation | Original 13/13 contracts; real pinned-weight profile and F1 integration pending. |\n'
                 '| F0 native dev I/O | DONE | Original f0-dev-io-v23 PASS on 64 sources / 448 variants, 112 tests. |\n'
                 '| F0 FGD / DFT CPU training and quality | IN PROGRESS | Preserve original CPU pilots; latest status in STATE; no quality verdict. |\n'
                 '| v22 blend frontier | IN PROGRESS | Three original owners complete; third owner metadata collection unfinished; no rescore. |\n'
                 '| W.4 / W.5 / W.6 | IN PROGRESS operations | Disk and eight-profile scope retained; no new GPU spend; all compute on Kaggle. |\n'
                 '| F1 predicted latents / training / gates / ablations / fANOVA | IN PROGRESS only for existing dev latents; training NOT STARTED | Independent F0 gates remain closed. |\n'
                 '| V.6 self-switch | NOT STARTED | Existing no-switch proposal retained; missing empirical evidence. |\n'
                 '| F2 freeze / prereg / final report | NOT STARTED | F1 remains gated; fresh-test scoring forbidden. |\n')
progress('RESULT v23/W.2 existing dataset: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile existing private W2 dataset',
           'Verify existing W2 version on Kaggle before any consumer; preserve CPU pair and collect missing Pareto seals. Bind evaluation only after final complete checkpoints; F1/F2 remain gated.',
           [dest, 'docs/v21/BLOCKED.md', 'docs/v23/RECONCILE_v23.md'])
print(json.dumps({k: record.get(k) for k in ('status', 'dataset', 'matches', 'files', 'message')}), flush=True)
