"""Bounded, offline tests; no live research process is signalled."""
import hashlib,json,os,pathlib,subprocess,tempfile,time,datetime
P=pathlib.Path;root=P.cwd();script=root/'tools/overnight_reminder.sh';out=P('docs/v11/handoff');results=[]
def run(args,**kw):return subprocess.run(args,capture_output=True,text=True,**kw)
def record(name,ok,detail):results.append({'test':name,'status':'PASS' if ok else 'FAIL','detail':detail})
def inventory(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file() and '.git' not in p.parts}
r=run(['bash','-n',str(script)]);shell=run(['bash','-c','command -v shellcheck']);sc=run(['shellcheck',str(script)]) if shell.returncode==0 else None
record('1 syntax',r.returncode==0 and (sc is None or sc.returncode==0),'bash -n rc='+str(r.returncode)+'; shellcheck '+('not installed (conditional)' if sc is None else str(sc.returncode)))
base=inventory(root/'docs/v11/handoff');r=run(['bash',str(script),'--dry-run','--once']);after=inventory(root/'docs/v11/handoff')
record('2 dry run',r.returncode==0 and base==after,r.stdout.strip())
snapshots_before=len(list(out.glob('AUTO_SNAPSHOT_20*.md')))
before=run(['git','status','--porcelain','--untracked-files=all']).stdout.splitlines();r=run(['bash',str(script),'--once']);after=run(['git','status','--porcelain','--untracked-files=all']).stdout.splitlines();changed=set(after)^set(before)
record('3 once',r.returncode==0 and (out/'REMINDER_DUE').exists() and len(list(out.glob('AUTO_SNAPSHOT_20*.md')))==snapshots_before+1 and all('docs/v11/handoff/' in s for s in changed),'rc='+str(r.returncode)+'; changed='+str(len(changed))+'; '+r.stderr[:300])
with tempfile.TemporaryDirectory() as td:
 fixture=P(td);(fixture/'docs/v11/handoff').mkdir(parents=True);env=dict(os.environ,WORKTREE_ROOT=str(fixture));before=inventory(fixture)
 first=subprocess.Popen(['bash',str(script)],cwd=fixture,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 for i in range(50):
  if (fixture/'docs/v11/handoff/.reminder.lock').exists():break
  time.sleep(.1)
 second=run(['bash',str(script),'--once'],cwd=fixture,env=env)
 record('4 singleton',second.returncode==0 and 'INSTANCE_EXISTS' in second.stdout,second.stdout.strip())
 (fixture/'docs/v11/handoff/DONE').touch();first.wait(timeout=70)
 record('W7 fixture cleanup',not (fixture/'docs/v11/handoff/.reminder.lock').exists(),'DONE stops first instance, exit='+str(first.returncode))
 (fixture/'STOP').touch();r=run(['bash',str(script),'--once'],cwd=fixture,env=env)
 record('5 STOP',r.returncode==0 and 'STOP_OR_DONE' in (fixture/'docs/v11/handoff/reminder.log').read_text(),'STOP fixture; no real STOP created')
 changed=[p for p in inventory(fixture) if p not in before and p!='STOP'];record('W6 scope',all(p.startswith('docs/v11/handoff/') for p in changed),str(changed))
r=run(['grep','-nE',r'kaggle|kill|git push|git commit|curl|wget|rm -rf',str(script)])
record('6 forbidden commands',r.returncode==1,'grep return code '+str(r.returncode))
stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
(out/f'reminder-tests-{stamp}.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
(out/'REMINDER_TESTS.md').write_text('# Kiểm thử reminder v11b\n\n'+'\n'.join('- '+r['test']+': **'+r['status']+'** — '+r['detail'] for r in results)+'\n\nNhịp 45/60 phút thực tế chưa được quan sát trong test ngắn; không suy ra W3/W4 đã PASS.\n')
print(json.dumps(results,ensure_ascii=False));assert all(r['status']=='PASS' for r in results)
