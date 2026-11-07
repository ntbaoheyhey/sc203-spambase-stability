"""New append-only v12 receipts and registry entries."""
import csv,datetime as dt,hashlib,json,os,pathlib,subprocess,time,resource
P=pathlib.Path;OUT=P(P('docs/v12/OUTPUT').read_text().strip());V11=P('outputs/v11_20261107T134644Z');V8=P('outputs/v8_20261107T051659Z');REG=P('registry/runs.jsonl')
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def read(p):return json.loads(P(p).read_text())
def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def put(p,x):
 P(p).parent.mkdir(parents=True,exist_ok=True)
 with P(p).open('x') as f:json.dump(x,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def artifact(p):return {'path':str(p),'sha256':sha(p)}
def csvfile(p,rows):
 with P(p).open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def stop():
 if P('STOP').exists():raise RuntimeError('STOP')
def launch(phase,script,estimate):
 stop();ctx={'utc':now(),'pid':os.getpid(),'phase':phase,'script':str(script),'script_sha256_at_launch':sha(script),'common_sha256':sha(__file__),'commit_sha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'device':'cpu','estimated_wall_s':estimate};p=OUT/(phase+'-launch.json');put(p,ctx);return dict(ctx,receipt=p,start=time.monotonic(),cpu_start=time.process_time())
def record(ctx,rid,parameters,artifacts=(),metrics=(),kind='stat',status='complete',parent='legacy_catalog',seed=11203,split='v5_validation_pilot'):
 r={k:ctx[k] for k in ['commit_sha','script_sha256_at_launch','phase','device','pid']};r.update(kind=kind,run_id='v12_'+rid,parent_run_id=parent,utc=now(),wall_s=time.monotonic()-ctx['start'],cpu_s=time.process_time()-ctx['cpu_start'],t4_hours=0,rtf=None,seed=seed,parameters=parameters,split=split,metrics=[artifact(p) for p in metrics],artifacts=[artifact(p) for p in [ctx['receipt'],*artifacts]],status=status)
 assert r['run_id'] not in {json.loads(l)['run_id'] for l in REG.read_text().splitlines()}
 with REG.open('a') as f:f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
 return r
