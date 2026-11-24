"""Read only local progress; write only the handoff directory, never interpret logs."""
import datetime as dt,json,pathlib,re,subprocess,os,math
P=pathlib.Path
version=os.environ.get('REMINDER_VERSION','v11');assert version in ('v11','v12','v13','v14','v16')
root=P.cwd();dest=P('docs')/version/'handoff';now=dt.datetime.now(dt.timezone.utc)
def safe(s):
 s=re.sub(r'(?<![\w./<>])/(?:Users|home|kaggle|opt|tmp|private)/[^\s\"\'<>]+','[path-redacted]',str(s))
 s=re.sub(r'(?i)(token|authorization|api[_-]?key|password|secret|signature)\s*[=:]\s*[^\s,;]+',r'\1=[redacted]',s)
 s=re.sub(r'\b(?:gh[pousr]_|sk-|hf_)[A-Za-z0-9_-]+','[redacted]',s)
 s=re.sub(r'https?://\S+\?\S+','[signed-url-redacted]',s)
 return s

def command(args):
 p=subprocess.run(args,text=True,capture_output=True);return safe(p.stdout.rstrip()) if p.returncode==0 else 'chưa khả dụng'
def newest(paths):return max(paths,key=lambda p:p.stat().st_mtime,default=None)
def describe(p):return str(p)+' | '+dt.datetime.fromtimestamp(p.stat().st_mtime,dt.timezone.utc).isoformat() if p else 'không có'
hand=P('docs')/version/('HANDOFF_'+version+'.md');stale=not hand.exists() or now.timestamp()-hand.stat().st_mtime>4500
lines=['HANDOFF_STALE' if stale else 'HANDOFF_FRESH','# AUTO SNAPSHOT '+now.isoformat(),'VN: '+now.astimezone(dt.timezone(dt.timedelta(hours=7))).isoformat(),'Branch: '+command(['git','branch','--show-current']),'HEAD: '+command(['git','rev-parse','HEAD']),'STOP: '+str(P('STOP').exists()),'DONE: '+str((dest/'DONE').exists()),'## Git (chỉ tên file)']
status=command(['git','status','--porcelain']);lines.extend([s[3:] for s in status.splitlines()])
f=newest(list(P('outputs').glob(version+'_*/status.json')))
if f:
 try:
  d=json.loads(f.read_text());lines+=['## Status '+str(f),safe(json.dumps({k:d.get(k) for k in ['phase','state','t4_hours','t4_by_account','cpu_hours','next','utc']},ensure_ascii=False))]
 except (ValueError,OSError):lines+=['status chưa đọc được']
if version=='v16':
 # The v8 summary is historical, not the current encumbered budget.
 ledgers=[P('outputs/v8_20261107T051659Z/budget-ledger-accounts.jsonl'),
          P('registry/v15-gpu-ledger.jsonl'),P('registry/v16-gpu-ledger.jsonl')]
 try:
  entries=[json.loads(row) for ledger in ledgers for row in ledger.read_text().splitlines() if row.strip()]
  assert entries and all(r['account'] in ('aajayagh','lquangnhtt') for r in entries)
  assert all(isinstance(r['t4_hours'],(int,float)) and not isinstance(r['t4_hours'],bool)
             and math.isfinite(r['t4_hours']) and r['t4_hours']>=0 for r in entries)
  total=math.fsum(r['t4_hours'] for r in entries)
  lines+=['Ledger encumbered T4-hours (actual + provisional/reserved): '+format(total,'.12f'),
          'Ledger sources: '+', '.join(map(str,ledgers)),
          'Launch gate58/cap60; this snapshot does not authorize a launch or report exact billing.']
 except (ValueError,OSError,KeyError,AssertionError):lines+=['Current ledger unavailable; no historical total substituted.']
else:
 ledger=P('outputs/v8_20261107T051659Z/budget-ledger.json')
 if ledger.exists():
  try:lines+=['Historical v8 ledger T4-hours: '+str(json.loads(ledger.read_text()).get('charged_t4_hours'))]
  except (ValueError,OSError):lines+=['ledger chưa đọc được']
lines+=['## Process: PID | elapsed | script']
names={p.name for p in P('scripts').rglob('*.py')}|{p.name for p in P('tools').glob('overnight_reminder*.sh')}
ps=subprocess.run(['ps','-axo','pid=,etime=,comm=,args='],capture_output=True,text=True).stdout
for line in ps.splitlines():
 fields=line.split(None,3)
 if len(fields)<4:continue
 tokens=fields[3].split()
 # Only executable argument tokens, never shell command bodies or their quoted content.
 if not re.search(r'(python[^/]*|bash|sh)$',fields[2],re.I):continue
 for token in tokens[1:3]:
  if token.startswith('-'):continue
  name=P(token).name
  if name in names:lines.append(f'{fields[0]} | {fields[1]} | {name}');break
logpath=newest([p for p in P('outputs').glob(version+'_*/*.log') if p.is_file()])
if logpath:lines+=['## Tail '+str(logpath)]+[safe(s) for s in logpath.read_text(errors='replace').splitlines()[-20:]]
lines+=['## Mtime','output: '+describe(newest([p for p in P('outputs').glob(version+'_*/**/*') if p.is_file()])),'docs: '+describe(newest([p for p in (P('docs')/version).rglob('*') if p.is_file() and dest not in p.parents])),'semantic: '+describe(hand if hand.exists() else None)]
text=safe('\n'.join(lines))+'\n';stamp=now.strftime('%Y%m%dT%H%M%S%fZ')
(dest/f'AUTO_SNAPSHOT_{stamp}.md').write_text(text)
(dest/'AUTO_SNAPSHOT_latest.md').write_text(text)
