"""Restart the absent status-only watcher; preserve all remote work."""
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
prior = read(base / 'watch/daemon.json')
assert subprocess.run(['ps', '-p', str(prior['pid'])], stdout=subprocess.DEVNULL).returncode != 0
processes = subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()
assert not any('tools/v16_watch.py' in s and ' -lc ' not in s for s in processes)
config = read('tools/v16_watch_config.json')
assert not any(config[k] for k in ('s2_auto_launch', 'push_wake', 'use_legacy_s2_dispatch'))
assert not (base / 'watch/STOP_WATCHER').exists()
with (base / 'local-only/watch/singleton.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
dest = base / 'v23/status-monitor-resume' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/status-only monitor continuation: authority=section 5/5b/5e; duplicate check=prior PID absent, no live watcher, free singleton and no STOP; account=none/GPU=0. Restart unchanged monitor with scientific auto-launch disabled; manual polls remain <=9 minutes; no external process signalled.')
shutil.copyfile(base / 'watch/daemon.json', dest / 'prior-daemon.json')
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
with (dest / 'watcher.log').open('xb') as log:
    process = subprocess.Popen(['/usr/bin/nohup', '/usr/bin/caffeinate', '-dimsu', '.qa/v16-metrics311/bin/python', 'tools/v16_watch.py'], env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
time.sleep(3)
assert process.poll() is None
current = read(base / 'watch/daemon.json')
assert current['pid'] != prior['pid']
record = dict(utc=utc(), status='STATUS_ONLY_WATCHER_RESUMED', documents=documents, prior_pid=prior['pid'], watcher_pid=current['pid'], launcher_pid=process.pid, scientific_auto_launch=False, external_processes_signalled=False, metric_calls=0, new_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/status-only monitor resumed; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 resume absent status-only monitor', 'Continue the existing finite F0 collection/dispatch wave; inspect its receipts, collect original Pareto source 05 and advance its unique successor. F1/F2 remain gated.', [dest / 'receipt.json', dest / 'prior-daemon.json', dest / Path(__file__).name])
print(json.dumps(record), flush=True)
