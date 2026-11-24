"""One explicitly authorized restart of the status-only watcher."""
from pathlib import Path
import datetime
import fcntl
import hashlib
import json
import subprocess
import time

base = Path(Path('docs/v16/OUTPUT').read_text().strip())
stamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
dest = base/'v21/amendment-2-resume'
dest.mkdir(exist_ok=False)
Path('docs/v20/PROGRESS.md').open('a').write(
    '\n'+stamp+' — PRE-STEP R/watcher-restart: authority=AUTHORIZATION.md amendment-2 A; '
    'duplicate check=prior daemon absent and singleton checked, original collector preserved; '
    'account=none, status-only, GPU=0. Prior inline command failed parsing before writes; '
    'use a compiled script for its one local preparation recovery.\n')
assert not Path('STOP').exists()
config = json.loads(Path('tools/v16_watch_config.json').read_text())
assert config['s2_auto_launch'] is False and config['use_legacy_s2_dispatch'] is False
old = json.loads((base/'watch/daemon.json').read_text())
assert subprocess.run(['ps', '-p', str(old['pid'])], stdout=subprocess.DEVNULL).returncode != 0
with (base/'local-only/watch/singleton.lock').open('a') as guard:
    fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
flag = base/'watch/STOP_WATCHER'
close = json.loads((base/'v21/stop-closeout/receipt.json').read_text())
assert hashlib.sha256(flag.read_bytes()).hexdigest() == close['watcher']['stop_flag']['sha256']
archived = dest/'STOP_WATCHER.previous'
archived.write_bytes(flag.read_bytes())
flag.unlink()
with (dest/'watcher.log').open('ab') as output:
    child = subprocess.Popen(['.qa/v16-metrics311/bin/python', 'tools/v16_watch.py'],
        stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
time.sleep(3)
assert child.poll() is None
current = json.loads((base/'watch/daemon.json').read_text())
assert current['pid'] == child.pid
receipt = dict(utc=stamp, pid=child.pid, prior_pid=old['pid'], status_only=True,
    script_sha256=hashlib.sha256(Path('tools/v16_watch.py').read_bytes()).hexdigest(),
    archived_stop=dict(path=str(archived), sha256=hashlib.sha256(archived.read_bytes()).hexdigest()),
    external_caffeinate_untouched=True, original_collector_preserved=True,
    new_jobs=0, new_metric_calls=0, new_gpu_hours=0)
(dest/'restart.json').write_text(json.dumps(receipt, indent=2)+'\n')
Path('docs/v16/OPERATIONAL_DEVIATIONS.md').open('a').write(
    '\n## v21 amendment-2 authorized watcher restart — '+stamp+'\n\n'
    'User 17:24Z superseded the earlier stop. The inline restart preparation failed parsing '
    'before side effects; a compiled script is its one local preparation recovery. Prior '
    'watcher absent and singleton free; archived the prior STOP_WATCHER bytes/hash, then '
    'restarted the unmodified watcher once with scientific auto-launch disabled. '
    'No collector, kernel or external caffeinate restarted. Receipt: '+str(dest/'restart.json')+'.\n')
state = json.loads(subprocess.check_output(['python3', 'scripts/v21/state_checkpoint.py',
    '--step', 'R status-only watcher restarted; original collector active',
    '--next', 'Re-enter before sole dev1 submissions; verify committed bundle and recipient receipts; preserve original collector.',
    '--handoff'], text=True))
paths = ['scripts/v21/resume_amendment2.py', 'docs/v20/PROGRESS.md',
    'docs/v16/OPERATIONAL_DEVIATIONS.md', 'docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md',
    str(archived), str(dest/'restart.json'), str(flag), state['evidence']]
with (base/'local-only/watch/git-publication.lock').open('a') as publication:
    fcntl.flock(publication, fcntl.LOCK_EX)
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip()
    for name in paths:
        path = Path(name)
        if path.exists():
            assert (b'/' + b'Users' + b'/') not in path.read_bytes()
        else:
            assert path == flag
    subprocess.run(['git', 'add', '--', *paths], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    subprocess.run(['git', 'commit', '-m', 'v21 restart status-only watcher under amendment-2'], check=True)
    subprocess.run(['git', 'push', 'origin', 'HEAD:refs/heads/research-v5-panel'], check=True)
print(json.dumps(receipt))
