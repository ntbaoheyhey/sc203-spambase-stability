"""Handoff an unsubmitted local waiter; preserve every remote owner/collector."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, utc

docs = reenter()
folder = Path('outputs/v16_20261108T162135Z/v20b/f0-sampler-v23')
pid = int(sys.argv[1])
dest = folder.parent.parent / 'v23/dispatch-handoff' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/W.1 local dispatch handoff: authority=v23 W.1/W.6, 5b and fix-1; '
         'duplicate check=original immutable sampler spec plus absent submission/intent/registry identity; '
         'account=lquangnhtt CPU/quota=0 GPU. The local waiter has no remote job or child; '
         'handoff only that waiter under the existing submission mutex. Preserve the original '
         'read-only collector, its serialized peer polls, every partial file and both CPU pilots.')
with (folder.parent.parent / '.remote-controller.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert not (folder / 'submission-intent.json').exists()
    assert not (folder / 'submission.json').exists()
    registry = json.loads((folder.parent / 'kaggle-runs.json').read_text())['runs']
    ref = json.loads((folder / 'spec.json').read_text())['ref']
    assert not any(row['ref'] == ref for row in registry)
    observed = subprocess.check_output(['ps', '-p', str(pid), '-o', 'command='], text=True).strip()
    assert observed.endswith(' .qa/v21/scripts/submit_sampler_v23.py'), observed
    processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True).splitlines()[1:]
    assert not any(int(line.split(None, 2)[1]) == pid for line in processes if line.strip())
    record = dict(utc=utc(), documents=docs, original_waiter_pid=pid,
                  original_waiter_command=observed.replace(str(Path.home()), '<HOME>'),
                  original_remote_identity=None, reason='Local read-account queue unnecessarily blocks a first write dispatch',
                  remedy='Use the existing remote-controller submission mutex; original collector retains read-account mutex',
                  remote_jobs_interrupted=0, collectors_interrupted=0, repeated_submissions=0, gpu_hours=0)
    (dest / 'intent.json').write_text(json.dumps(record, indent=2) + '\n')
    os.kill(pid, signal.SIGTERM)
    for attempt in range(20):
        probe = subprocess.run(['ps', '-p', str(pid), '-o', 'command='], text=True, capture_output=True)
        if probe.returncode != 0:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError('Original local waiter still exists; no replacement dispatch')
    assert not (folder / 'submission-intent.json').exists() and not (folder / 'submission.json').exists()
    (dest / 'result.json').write_text(json.dumps(dict(record, status='UNSUBMITTED_LOCAL_WAITER_HANDOFF_COMPLETE'), indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/W.1 local-only waiter handoff complete; no remote owner interrupted; evidence=' + str(dest / 'result.json'))
checkpoint('v23 remove unnecessary pre-submit wait without interrupting collectors',
           'First-submit the unchanged f0-sampler-v23 using the existing submission mutex; retain original collectors '
           'and paired CPU pilots. Complete W.3 research and wait for W.1 before GPU recovery.', [dest])
subprocess.run(['python3', 'scripts/v21/phase_r_step.py', 'submit', str(folder), '--next',
                'Collect the original f0-sampler-v23 after completion without replay. W.1 must pass before GPU recovery. '
                'Preserve original CPU pilots and Pareto collection; finish W.3 research and Kaggle-only W.2 dataset preparation.'], check=True)
