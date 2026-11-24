"""v12 namespace regression tests use only a temporary fixture."""
from common import *
import tempfile
script=P('tools/overnight_reminder.sh').resolve();results=[]
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,**kw)
results.append({'test':'syntax','pass':run(['bash','-n',str(script)]).returncode==0})
with tempfile.TemporaryDirectory() as td:
 root=P(td);dest=root/'docs/v12/handoff';dest.mkdir(parents=True);env=dict(os.environ,WORKTREE_ROOT=str(root),REMINDER_VERSION='v12');args=['bash',str(script)]
 before={str(p) for p in root.rglob('*')};r=run(args+['--dry-run','--once'],cwd=root,env=env);results.append({'test':'dry_no_writes','pass':before=={str(p) for p in root.rglob('*')} and r.returncode==0})
 r=run(args+['--once'],cwd=root,env=env);results.append({'test':'once','pass':r.returncode==0 and (dest/'REMINDER_DUE').exists() and len(list(dest.glob('AUTO_SNAPSHOT_20*')))==1})
 child=subprocess.Popen(args,cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for _ in range(100):
  if (dest/'.reminder.lock').exists():break
  time.sleep(.02)
 r=run(args+['--once'],cwd=root,env=env);results.append({'test':'singleton','pass':'INSTANCE_EXISTS' in r.stdout})
 (root/'STOP').touch()
 # bounded per-call wait; process checks STOP every 60 seconds; no signals.
 try:child.wait(timeout=61)
 except subprocess.TimeoutExpired:results.append({'test':'STOP_cleanup','pass':False})
 else:results.append({'test':'STOP_cleanup','pass':child.returncode==0 and not (dest/'.reminder.lock').exists()})
 results.append({'test':'scope','pass':all(str(p.relative_to(root)).startswith('docs/v12/handoff/') or p.name=='STOP' for p in root.rglob('*') if p.is_file())})
results.append({'test':'forbidden','pass':run(['rg','-n',r'kaggle|kill|git push|git commit|curl|wget|rm -rf',str(script)]).returncode==1})
put(P('docs/v12/handoff/reminder-tests.json'),{'utc':now(),'results':results,'shellcheck':'not installed per v11; bash syntax checked','cadence':'not yet observed','script':artifact('tools/overnight_reminder.sh'),'helper':artifact('tools/overnight_snapshot.py')});print(results)
assert all(x['pass'] for x in results)
