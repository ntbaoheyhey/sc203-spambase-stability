"""Read-only mount diagnosis and original CPU progress; no dataset mutation."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import fcntl
import time

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/mount-diagnosis' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/W.2 mount diagnosis: authority=W.2/W.6 and 5b/5e; duplicate check=original ERROR/diagnostic receipt and original W1 PASS, no recovery submission; account=lquangnhtt/read-only/quota=0 GPU. Check original JSON bindings, canonical notebook mount resolver, dataset absence, and original CPU logs. No model, metric, audio download or remote mutation.')
original = base / 'v20b/f0-dataset-v2-v23'
sampler = base / 'v20b/f0-sampler-v23'
pins = {}
for folder, names in [(original, ['inputs.json', 'spec.json', 'diagnostic-collection.json']),
                      (sampler, ['summary-collection.json', 'inputs.json', 'submission.json',
                                 'collected-summary/f0-sampler-replay/result.json',
                                 'collected-summary/prepared-f0-v23/manifest.json'])]:
    for name in names:
        p = folder / name
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
        pins[str(p)] = sha(p)
spec = read(original / 'inputs.json')
replay = read(sampler / 'collected-summary/f0-sampler-replay/result.json')
manifest = read(sampler / 'collected-summary/prepared-f0-v23/manifest.json')
assert replay['status'] == 'PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY'
assert replay['source_hashes'] == spec['original_source_hashes']
assert replay['original_submission_pins'] == spec['original_submission_pins']
assert manifest['original_manifest'] == spec['train_manifest']
assert manifest['original_cache'] == spec['train_cache'] and manifest['sigma'] == spec['sigma']
for name, digest in spec['source_hashes'].items():
    assert sha(base / 'v23/prepared-dataset-preparation-v2/package' / name) == digest
resolver = Path('.qa/v21/scripts/owner_mounted_pin_v22.py')
assert "root/'notebooks'/owner_ref/logical_name" in resolver.read_text()
record = dict(utc=utc(), documents=docs, original_pins=pins,
    metadata_bindings_match=True, worker_source_pins_match=True,
    cause='One-level */f0-sampler-replay/result.json glob misses canonical notebooks/owner/slug mounted output',
    resolver=dict(path=str(resolver), sha256=sha(resolver)),
    remedy='Use explicit original owner path and collected result SHA256, then verify all unchanged original bindings',
    original_failure_stage='verify_original_replay', original_creation_intent_present=False,
    new_jobs=0, metric_calls=0, gpu_hours=0, dataset_mutations=0)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
import remote
import common
import requests
send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
original_mutex = remote.mutex
def wait_account(kind='cpu-worker'):
    if kind != 'remote-read-' + spec['account']:
        return original_mutex(kind)
    handle = (common.OUT / ('.' + kind + '.lock')).open('a')
    started = time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return handle
        except BlockingIOError:
            if time.monotonic() - started > 45:
                handle.close()
                raise
            time.sleep(.5)
remote.mutex = wait_account
session = None
try:
    session = Session(spec['account'], dest / 'owner-listing', {'ListDatasets'}, read_only_account_lock=True)
    refs = []
    complete = False
    for page in range(1, 21):
        datasets = session.api.dataset_list(mine=True, page=page)
        if not datasets:
            complete = True
            break
        refs.extend(item.ref for item in datasets)
    record['owner_listing'] = dict(complete=complete, refs=refs)
    record['dataset'] = dict(ref=spec['dataset'], absence_confirmed=complete and spec['dataset'] not in refs,
        absence_basis='Complete authenticated owner ListDatasets inventory; earlier GetDataset 403 proves nothing')
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = send
    remote.mutex = original_mutex
paths = [dest]
observations = []
for name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-dev-io-v23'):
    folder = base / 'v20b' / name
    before = set((folder / 'polls').iterdir())
    result = subprocess.run(['.qa/v15-remote/bin/python', 'scripts/v20/kaggle_progress.py', str(folder)],
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (dest / (name + '.redacted.log')).write_text(result.stdout.replace(str(Path.home()), '<HOME>'))
    added = sorted(set((folder / 'polls').iterdir()) - before)
    paths.extend(added)
    observations.append(dict(job=name, returncode=result.returncode, paths=list(map(str, added))))
record['original_progress'] = observations
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — W.2 mounted path diagnosis\n\n'
                 '- Item: original dataset worker fails before creation; replay and manifest bindings match.\n'
                 '- Cause: shallow glob does not match the canonical notebooks/owner/slug mount layout used by the existing resolver.\n'
                 '- Evidence: `' + str(dest / 'receipt.json') + '`. Dataset absence is recorded independently.\n'
                 '- Attempts: one original pre-metric failure; no recovery submitted.\n'
                 '- Next: one distinct CPU recovery using explicit original owner/result hash and bounded, stage-specific diagnostics.\n'
                 '- User decision: none for this infrastructure remedy; scientific gates unchanged.\n')
paths.append('docs/v21/BLOCKED.md')
progress('RESULT v23/W.2 mount diagnosis; original source/manifest pins match; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 diagnose original W2 mount lookup',
           'Prepare one W2 CPU recovery with explicit original notebook/result hash; verify dataset absence and preserve original CPU training. Collect only missing Pareto summaries and original native-dev timing.', paths)
print(json.dumps(record), flush=True)
