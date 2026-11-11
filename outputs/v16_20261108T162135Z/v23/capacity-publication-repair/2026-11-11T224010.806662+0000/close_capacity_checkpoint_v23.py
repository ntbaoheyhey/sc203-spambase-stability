"""Finish local publication only; never replay successful remote dispatch."""
import base64
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21']
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
prepared = base/'v23/f0-capacity-access-continuation-v1'
dest = base/'v23/capacity-publication-repair'/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
progress('PRE-STEP v23/local publication closeout: authority=5b/fix-1; duplicate check=preserved successful original submission and local staged paths; account=none/GPU=0. Archive the extra-newline preparation snapshot as byte-exact JSON and finish only local Git checkpoints. No remote retry, test or scientific call.')
bad = prepared/'initial-extra-newline-run.py'
archive = prepared/'initial-extra-newline-run-bytes.json'
assert not archive.exists()
archive.write_text(json.dumps(dict(original_path=str(bad), sha256=sha(bad),
    bytes=bad.stat().st_size, base64=base64.b64encode(bad.read_bytes()).decode()), indent=2)+'\n')
allowed = {'docs/v20/PROGRESS.md', 'docs/v21/BLOCKED.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md'}
prefixes = [str(prepared)+'/', str(base/'v20b/dft-f0-render-17-r1-v23')+'/',
    str(base/'v21/state-checkpoints/2026-11-11T223821.523389+0000')+'/',
    str(base/'v23/final-score-access/2026-11-11T223147.234892+0000')+'/']
guard = base/'local-only/watch/git-publication.lock'
with guard.open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    staged = subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).decode().strip('\0').split('\0')
    assert staged and all(p in allowed or any(p.startswith(pre) for pre in prefixes) for p in staged)
    original_docs = {}
    for p in sorted(allowed):
        if p in staged:
            original_docs[p] = subprocess.check_output(['git', 'show', ':'+p]).decode()
    (dest/'original-staged-documents.json').write_text(json.dumps(original_docs, indent=2)+'\n')
    subprocess.run(['git', 'restore', '--staged', '--', *staged], check=True)
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip()

folder = base/'v20b/fgd-f0-render-18-dist-v23'
result = read(folder/'submission-result.json')
identity = read(folder/'submission.json')
assert result['status'] == 'SUBMITTED_VERIFIED_PRIVATE_CPU'
assert identity['kernel_id'] > 0 and identity['version'] == 1
operations = [p.parent for p in (base/'v21/operations').glob('*/result.json')
    if read(p).get('folder') == str(folder) and read(p).get('action') == 'submit']
assert len(operations) == 1
paths = [p for p in staged if p != str(bad)]
paths += [archive, folder, 'registry/v20-runs.jsonl', base/'v20b/kaggle-runs.json']
for op in operations:
    paths += [op/'result.json']
    log = op/('command.redacted.log' if (op/'command.redacted.log').exists() else 'command.log')
    paths.append(log)
record = dict(utc=utc(), status='LOCAL_CHECKPOINT_ONLY_NO_REMOTE_REPLAY',
    original_staged_paths=staged, archived_snapshot=dict(path=str(archive), sha256=sha(archive)),
    preserved_submission=dict(path=str(folder/'submission.json'), sha256=sha(folder/'submission.json')),
    remote_calls=0, metric_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT v23/local publication closeout: original FGD partition 18 is submitted once; byte-exact preparation snapshot preserved; evidence='+str(dest/'receipt.json'))
checkpoint('v23 preserve original F0 dispatch and finish local checkpoint',
    'Collect original DFT scorer failure. Continue only unsubmitted partition 19 and confirmed capacity recovery; preserve all active owners and full-support F0 gates.', paths+[dest])
print(json.dumps(dict(status=record['status'], receipt=str(dest/'receipt.json'))), flush=True)
