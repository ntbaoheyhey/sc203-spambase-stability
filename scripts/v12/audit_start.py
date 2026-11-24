"""v12 local audit, append-only evidence; no remote actions."""
import datetime as dt, hashlib, json, os, pathlib, re, subprocess, sys, time
P=pathlib.Path
V8=P('outputs/v8_20261107T051659Z'); V11=P('outputs/v11_20261107T134644Z')
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def put(p,x):
 with P(p).open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2);f.write('\n')
assert not P('STOP').exists()
start=time.monotonic(); utc=dt.datetime.now(dt.timezone.utc);stamp=utc.strftime('%Y%m%dT%H%M%SZ');out=P('outputs/v12_'+stamp);out.mkdir()
prompt=P(sys.argv[1]).read_text();block=prompt.split('```')[1].strip('\n')
put(out/f'run-gate-{stamp}.json',{'utc':utc.isoformat(),'confirmation_block_verbatim':block,'prompt_sha256':sha(sys.argv[1]),'authorized_accounts':['aajayagh'],'second_account':None,'cap':60,'gate':58,'reserve':2,'route':'A0 B-offline L2 PREREG B1 B2 R2 R3/R4 P0-P7 Z; blockers -> independent CPU backlog','permissions_source':'user-attached v12 prompt, not previous receipts'})
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip();assert branch=='research-v5-panel'
previous=json.loads((V11/'a0-audit-20261107T134644Z.json').read_text())
r={'utc':utc.isoformat(),'head':head,'branch':branch,'stop_absent':True,'pid':os.getpid(),'script':'scripts/v12/audit_start.py','script_sha256_at_launch':sha(__file__),'locks':{},'shards':{},'processes':[],'mismatches':[]}
names={p.name for p in P('scripts').rglob('*.py')}|{'overnight_reminder.sh'}
for line in subprocess.check_output(['ps','-axo','pid=,ppid=,etime=,comm=,args='],text=True).splitlines():
 f=line.split(None,4)
 if len(f)<5 or not re.search(r'(python[^/]*|bash|sh)$',f[3],re.I):continue
 for token in f[4].split()[1:3]:
  if P(token).name in names and int(f[0])!=os.getpid():r['processes'].append({'pid':int(f[0]),'ppid':int(f[1]),'elapsed':f[2],'script':P(token).name});break
for name,old in previous['locks'].items():
 p=V8/name;d=json.loads(p.read_text()); checks={f:sha(f)==h for f,h in d['files'].items()};r['locks'][name]={'sha256':sha(p),'matches_previous':sha(p)==old['sha256'],'dependencies':checks}
 if not all(checks.values()) or sha(p)!=old['sha256']:r['mismatches'].append(name)
for p,h in [(P('docs/v11/PREREG_v11.md'),'5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232'),(V11/'split-final.json','7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022')]:
 r['locks'][str(p)]={'sha256':sha(p),'matches_previous':sha(p)==h}
 if sha(p)!=h:r['mismatches'].append(str(p))
for i in (1,2):
 folder=V8/f'dataset-s{i}';p=folder/'payload/SC203_v8_inputs.bin';build=json.loads((folder/'build.json').read_text());intent=json.loads((folder/'upload-intent.json').read_text());h=sha(p);checks=json.loads((V8/f'inputs/verification-s{i}.json').read_text())['files'];bad=[f for f,x in checks.items() if sha(V8/'inputs'/f)!=x]
 r['shards'][str(i)]={'archive':str(p),'sha256':h,'bytes':p.stat().st_size,'matches':h==build['sha256']==previous['shards'][str(i)]['sha256'] and sha(folder/'build.json')==intent['build_sha256'],'flac_checked':len(checks),'bad':bad,'upload_receipt':(folder/'upload.json').exists(),'verified_receipt':(folder/'verified.json').exists(),'intents':{str(f):sha(f) for f in folder.glob('*intent.json')}}
 if bad or not r['shards'][str(i)]['matches']:r['mismatches'].append(f'shard{i}')
r['audio_receipts']=len(list((V8/'inputs/audio').glob('*/audio.json')));r['submission_intents']=[str(p) for p in V8.rglob('submission-intent.json')];r['ledger']={'path':str(V8/'budget-ledger.json'),'sha256':sha(V8/'budget-ledger.json'),'value':json.loads((V8/'budget-ledger.json').read_text())};r['wall_s']=time.monotonic()-start
put(out/f'a0-audit-{stamp}.json',r);put(out/'status.json',{'utc':utc.isoformat(),'phase':'A0','state':'running','t4_hours':r['ledger']['value']['charged_t4_hours'],'next':'B-offline + L2','output':str(out)})
P('docs/v12/OUTPUT').write_text(str(out)+'\n')
print(json.dumps({'output':str(out),'processes':r['processes'],'mismatches':r['mismatches'],'flac_checked':sum(x['flac_checked'] for x in r['shards'].values()),'submission_intents':r['submission_intents']}))
assert not r['processes'] and not r['mismatches'] and not r['submission_intents']
