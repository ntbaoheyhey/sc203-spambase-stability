"""Append-only experiment records; local CPU only."""
import csv, datetime as dt, hashlib, importlib.metadata, json, os, pathlib, subprocess, time
P=pathlib.Path
OUT=P('outputs/v11_20261107T134644Z')
V5=P('outputs/v5_panel_20261106T025157Z')
V7=P('outputs/v7b_20261107T042646Z')
B1=V5/'b1/download/outputs'/V5.name/'b1/panel'
REG=P('registry/runs.jsonl')
SEED=11203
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
def check_stop():
    if P('STOP').exists():raise RuntimeError('STOP requested')
def append(r):
    if REG.exists():assert r['run_id'] not in {json.loads(x)['run_id'] for x in REG.read_text().splitlines()}
    with REG.open('a') as f:f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())
def launch(phase,script,estimate):
    check_stop();commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    receipt={'utc':now(),'pid':os.getpid(),'script':str(script),'script_sha256_at_launch':sha(script),'common_sha256':sha(__file__),'device':'cpu','estimated_wall_s':estimate,'commit_sha':commit,'phase':phase,'prereg':artifact('docs/v11/PREREG_v11.md'),'prereg_commit':read(OUT/'prereg-commit.json')['commit_sha']}
    path=OUT/(phase+'-launch.json');put(path,receipt)
    status(phase,'running','CPU phase in progress')
    return dict(receipt,receipt=path,start=time.monotonic(),cpu_start=time.process_time())
def status(phase,state,next):
    p=OUT/'status.json';old=read(p);old.update(phase=phase,state=state,next=next,utc=now(),t4_hours=23.693539570463336)
    p.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
def record(ctx,rid,kind,parameters,artifacts=(),metrics=(),parent='legacy_catalog',wall_s=None,cpu_s=None,status_value='complete'):
    wall=time.monotonic()-ctx['start'] if wall_s is None else wall_s
    cpu=time.process_time()-ctx['cpu_start'] if cpu_s is None else cpu_s
    append({'run_id':rid,'parent_run_id':parent,'phase':ctx['phase'],'kind':kind,'commit_sha':ctx['commit_sha'],'script_sha256_at_launch':ctx['script_sha256_at_launch'],'device':'cpu','wall_s':wall,'cpu_s':cpu,'t4_hours':0,'rtf':None,'seed':SEED,'parameters':parameters,'split':'v5_validation_pilot','metrics':[artifact(p) for p in metrics],'artifacts':[artifact(p) for p in [ctx['receipt'],*artifacts]],'status':status_value,'utc':now(),'pid':os.getpid()})
def catalog(ctx):
    if REG.exists():return
    files=[V7/'registry-f1.jsonl',V7/'blend-verification.json',V5/'b2/analysis/summary.json',V5/'b2/sweep-spec.json']
    record(ctx,'legacy_catalog','stat',{'scope':'append-only index connecting legacy registries; old launch hashes unknown, not inferred','legacy_launch_sha256':None},files,parent=None,wall_s=0,cpu_s=0)
def versions():return {m:importlib.metadata.version(m) for m in ['numpy','scipy','scikit-learn','optuna','soundfile']}
