"""Exercise v15 reminder only in a temporary worktree fixture."""
from common import *
import tempfile
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--receipt', default='docs/v15/handoff/reminder-tests.json')
args = parser.parse_args()
assert Path(args.receipt).parent == DOCS / 'handoff'

script = Path('tools/overnight_reminder_v15.sh').resolve()
results = []


def run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


results.append({'test': 'bash_syntax', 'pass': run(['bash', '-n', str(script)]).returncode == 0})
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    dest = root / 'docs/v15/handoff'
    dest.mkdir(parents=True)
    environment = dict(os.environ, WORKTREE_ROOT=str(root), REMINDER_VERSION='v15')
    command = ['bash', str(script)]
    before = {str(p) for p in root.rglob('*')}
    r = run(command + ['--dry-run', '--once'], cwd=root, env=environment)
    results.append({'test': 'dry_no_writes', 'pass': r.returncode == 0 and before == {str(p) for p in root.rglob('*')}})
    r = run(command + ['--once'], cwd=root, env=environment)
    results.append({'test': 'once_namespace', 'pass': r.returncode == 0 and (dest / 'REMINDER_DUE').exists() and len(list(dest.glob('AUTO_SNAPSHOT_20*'))) == 1})
    child = subprocess.Popen(command, cwd=root, env=environment, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        if (dest / '.reminder.lock').exists():
            break
        time.sleep(.02)
    r = run(command + ['--once'], cwd=root, env=environment)
    results.append({'test': 'singleton', 'pass': 'INSTANCE_EXISTS' in r.stdout})
    (root / 'STOP').touch()
    try:
        child.wait(timeout=60)
        passed = child.returncode == 0 and not (dest / '.reminder.lock').exists()
    except subprocess.TimeoutExpired:
        passed = False
    results.append({'test': 'STOP_owner_cleanup', 'pass': passed})
    results.append({'test': 'write_scope', 'pass': all(str(p.relative_to(root)).startswith('docs/v15/handoff/') or p.name == 'STOP' for p in root.rglob('*') if p.is_file())})
results.append({'test': 'forbidden_commands', 'pass': run(['rg', '-n', r'kaggle|kill|git push|git commit|curl|wget|rm -rf', str(script)]).returncode == 1})
put(args.receipt, {'utc': now(), 'results': results,
    'script': artifact('tools/overnight_reminder_v15.sh'), 'helper': artifact('tools/overnight_snapshot_v15.py'),
    'shellcheck': 'not yet established', 'push_mode': 'none', 'cadence': 'real45/60minute cadence not yet observed'})
print(json.dumps(results))
assert all(r['pass'] for r in results)
