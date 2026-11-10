"""Repair compact state rendering and reconcile already completed operations."""
import fcntl
import hashlib
import json
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
dest = base/'v21/state-length-repair-v1'
dest.mkdir(exist_ok=False)
source = Path('scripts/v21/state_checkpoint.py')
with (base/'local-only/watch/v21-state.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    before = source.read_text()
    shutil.copyfile(source, dest/'state_checkpoint_before.py')
    progress('PRE-STEP 5e/local STATE length repair: authority=AUTHORIZATION.md fix-1/fix-3; duplicate check=existing operation results and preserved collector processes, zero remote replay; account=none/GPU=0. Keep full process/job evidence while removing redundant terminal rows and compressing process display.')
    needle = "display_jobs = jobs if len(jobs) <= 18 else pending + [j for j in jobs if j not in pending][-4:]"
    assert before.count(needle) == 1
    after = before.replace(needle, "display_jobs = jobs if len(jobs) <= 18 else pending")
    needle = "lines += ['- '+line for line in processes]"
    assert after.count(needle) == 1
    after = after.replace(needle, "lines += ['Process PIDs: '+', '.join(line.split()[0] for line in processes)+'; complete commands and elapsed times are preserved in the evidence file.']")
    candidate = Path('.qa/v21/scripts/state_checkpoint_compact_processes.py')
    candidate.write_text(after)
    py_compile.compile(str(candidate), doraise=True)
    shutil.copyfile(candidate, source)
    shutil.copyfile(candidate, dest/candidate.name)
    py_compile.compile(str(source), doraise=True)

paths = [dest, source]
observations = []
for path in sorted((base/'v21/operations').glob('bounded-observation-2026-11-10T2349*/result.json')):
    if subprocess.run(['git', 'cat-file', '-e', 'HEAD:'+str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
        continue
    record = read(path)
    folder = Path(record['folder'])
    observations.append(dict(path=str(path), sha256=sha(path), action=record['action'], returncode=record['returncode']))
    paths += [path, path.parent/'command.redacted.log', folder/'latest-status.json', folder/'polls']
    receipt = folder/'metadata-collection.json'
    if receipt.exists():
        assert all(sha(pin['path']) == pin['sha256'] for pin in read(receipt)['files'])
        paths += [receipt, folder/'collected']
record = dict(utc=utc(), status='LOCAL_STATE_RENDERING_REPAIRED',
    diagnosis='Concurrent read-only operation processes caused 61 display lines; full evidence was already written before the length assertion. No remote or scientific operation failed.',
    source_before_sha256=hashlib.sha256(before.encode()).hexdigest(), source_after_sha256=sha(source),
    operations_reconciled=observations, remote_replays=0, metric_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT 5e/local STATE length repair: redundant terminal display rows removed, complete evidence retained; original operation results reconciled without repeating transport; evidence='+str(dest/'receipt.json'))
checkpoint('v21 repair compact STATE display and reconcile original observations',
    'Collect/import the original codec metadata export and F0 staging bootstrap; prepare efficient original ablation metadata transport while monitoring existing owners.', paths)
assert len(Path('docs/v21/STATE.md').read_text().splitlines()) <= 60
print(json.dumps(record), flush=True)
