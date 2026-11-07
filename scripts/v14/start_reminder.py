"""Start the checked v14 reminder after its predecessor exits gracefully."""
from common import *
ctx=launch('reminder-start-v2','scripts/v14/start_reminder.py')
stop()
old=Path('docs/v13/handoff/.reminder.lock')
if old.exists():
 pid=old.read_text().strip()
 assert subprocess.run(['ps','-p',pid],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode!=0, 'Previous reminder still running; wait without signals'
assert all(r['pass'] for r in read('docs/v14/handoff/reminder-tests.json')['results'])
env=dict(os.environ, REMINDER_VERSION='v14', WORKTREE_ROOT=str(Path.cwd()))
with (DOCS/'handoff/reminder-launch.redacted.log').open('xb') as log:
 proc=subprocess.Popen(['caffeinate','-dimsu','bash','tools/overnight_reminder.sh'],env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
put(OUT/'reminder-process-launch.json',{'utc':now(),'pid':proc.pid,'command':['caffeinate','-dimsu','bash','tools/overnight_reminder.sh'],'script':artifact('tools/overnight_reminder.sh'),'snapshot_script':artifact('tools/overnight_snapshot.py'),'version':'v14','push_mode':'none','deadline_utc':'2026-11-08T15:00:00Z'})
record(ctx,'v14_reminder_start',[OUT/'reminder-process-launch.json'])
print(json.dumps({'pid':proc.pid,'receipt':str(OUT/'reminder-process-launch.json')}))
