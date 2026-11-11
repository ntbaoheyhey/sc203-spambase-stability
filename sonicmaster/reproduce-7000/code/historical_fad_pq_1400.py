import os,sys,subprocess,json,gzip,base64,hashlib,time,importlib.metadata,csv
from pathlib import Path
if os.environ.get('SONIC_METRICS_READY') != '1':
 subprocess.run([sys.executable,'-m','pip','install','-q','numpy==1.26.4','scipy==1.14.1','laion-clap==1.1.7','audiobox-aesthetics==0.0.4'],check=True)
 os.environ['SONIC_METRICS_READY']='1'
 os.execv(sys.executable,[sys.executable]+sys.argv)
import numpy as np
from scipy.linalg import sqrtm
OUT=Path('/kaggle/working/sonicmaster_1400_fad_pq');OUT.mkdir(parents=True,exist_ok=True)
META=json.loads(gzip.decompress(base64.b64decode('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')));BRANCHES=['clean','input','vae','sonicmaster'];ids={r['sample_id']:r for r in META}
def atomic_json(p,obj):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(p)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
print('Enumerating attached Kaggle outputs',flush=True)
by_name={}
for p in Path('/kaggle/input').rglob('*.wav'):
 if p.name in by_name:raise RuntimeError('Duplicate attached WAV filename: '+p.name)
 by_name[p.name]=p
paths={};missing=[]
for sid in ids:
 for b in BRANCHES:
  name=f'{sid}_{b}.wav';p=by_name.get(name)
  if p is None:missing.append(name)
  else:paths[(sid,b)]=p
if missing:raise RuntimeError(f'Missing {len(missing)} audio files; first={missing[:10]}')
if len(paths)!=5600:raise RuntimeError(f'Expected 5600 sample-branch files; got {len(paths)}')
expected={}
for p in Path('/kaggle/input').rglob('audio_inventory.csv'):
 for r in csv.DictReader(p.open(encoding='utf-8-sig')):
  name=Path(r['path']).name
  if name.endswith('.wav'):
   sid_branch=name[:-4].rsplit('_',1);expected[(sid_branch[0],sid_branch[1])]=r['sha256']
if len(expected)!=5600:raise RuntimeError(f'Expected 5600 expected hashes; got {len(expected)}')
import soundfile as sf
verified=[]
for n,(key,p) in enumerate(paths.items(),1):
 sid,b=key
 if sid not in ids or b not in BRANCHES:raise RuntimeError(f'Unexpected output file {p}')
 info=sf.info(p)
 if info.samplerate!=44100 or info.channels!=2 or info.frames<1:raise RuntimeError(f'Unexpected WAV format {p}')
 h=sha(p)
 if h!=expected[(sid,b)]:raise RuntimeError(f'Hash mismatch {sid} {b}')
 verified.append({'sample_id':sid,'branch':b,'sha256':h,'frames':info.frames,'subtype':info.subtype})
 if n%500==0:print(f'Audio and hashes verified {n}/5600',flush=True)
atomic_json(OUT/'audio_verification.json',{'samples':1400,'sources':200,'variants_per_source':7,'audio_files':len(verified),'all_hashes_match':True,'sample_rate':44100,'channels':2})
import torch,laion_clap
from laion_clap import CLAP_Module
print('Loading LAION CLAP 1.1.7',flush=True)
clap=CLAP_Module(enable_fusion=False);clap.load_ckpt();clap.eval()
# Clean reference embedding is computed once per source and paired to all seven variants.
clean_sid={}
for r in META:clean_sid.setdefault(r['source_id'],r['sample_id'])
requests=[(src,'clean',paths[(sid,'clean')]) for src,sid in clean_sid.items()]
for b in ['input','vae','sonicmaster']:
 requests.extend((r['sample_id'],b,paths[(r['sample_id'],b)]) for r in META)
emb_path=OUT/'clap_embeddings.npz';emb={}
if emb_path.exists():
 z=np.load(emb_path,allow_pickle=False);emb={k:z[k] for k in z.files}
def save_emb():np.savez_compressed(emb_path,**emb)
for start in range(0,len(requests),32):
 batch=[x for x in requests[start:start+32] if f'{x[0]}::{x[1]}' not in emb]
 if batch:
  arr=clap.get_audio_embedding_from_filelist([str(x[2]) for x in batch],use_tensor=False)
  if len(arr)!=len(batch):raise RuntimeError('CLAP batch length mismatch')
  for x,v in zip(batch,arr):emb[f'{x[0]}::{x[1]}']=np.asarray(v,dtype=np.float64)
  save_emb()
 if start%800==0:print(f'CLAP embeddings {min(start+32,len(requests))}/{len(requests)}',flush=True)
def fad(a,b):
 m1=a.mean(0);m2=b.mean(0);s1=np.cov(a,rowvar=False);s2=np.cov(b,rowvar=False);cm=sqrtm(s1@s2)
 if np.iscomplexobj(cm):cm=cm.real
 return float((m1-m2)@(m1-m2)+np.trace(s1+s2-2*cm))
groups={'single':[r for r in META if int(r['num_degradations'])==1],'double_triple':[r for r in META if int(r['num_degradations']) in [2,3]],'all':META}
fad_rows=[]
for g,rs in groups.items():
 ref=np.stack([emb[f"{r['source_id']}::clean"] for r in rs])
 for b in ['input','vae','sonicmaster']:
  pred=np.stack([emb[f"{r['sample_id']}::{b}"] for r in rs])
  fad_rows.append({'group':g,'branch':b,'n_samples':len(rs),'n_sources':len({r['source_id'] for r in rs}),'fad_clap':fad(ref,pred)})
atomic_json(OUT/'fad_clap.json',{'protocol':'Upstream paired clean CLAP embedding lookup and one global Frechet distance per group; no shard averaging','rows':fad_rows})
print('FAD-CLAP complete',flush=True)
from audiobox_aesthetics.infer import initialize_predictor
print('Loading Audiobox Aesthetics predictor',flush=True);predictor=initialize_predictor()
pq_path=OUT/'pq_records.jsonl';pq={};done=set()
if pq_path.exists():
 for line in pq_path.open(encoding='utf-8'):
  x=json.loads(line);key=(x['sample_id'],x['branch']);done.add(key);pq[f'{key[0]}::{key[1]}']=x['scores']
score_requests=[(sid,'clean',paths[(sid,'clean')]) for sid in clean_sid.values()]
for b in ['input','vae','sonicmaster']:
 score_requests.extend((r['sample_id'],b,paths[(r['sample_id'],b)]) for r in META)
with pq_path.open('a',encoding='utf-8') as out:
 todo=[x for x in score_requests if (x[0],x[1]) not in done]
 for start in range(0,len(todo),16):
  batch=todo[start:start+16];res=predictor.forward([{'path':str(x[2])} for x in batch])
  if len(res)!=len(batch):raise RuntimeError('Audiobox batch length mismatch')
  for x,v in zip(batch,res):
   if not isinstance(v,dict) or not v:raise RuntimeError(f'Unexpected PQ result for {x[0]}')
   v={k:float(value) for k,value in v.items()};rec={'sample_id':x[0],'branch':x[1],'scores':v};out.write(json.dumps(rec)+'\n');pq[f'{x[0]}::{x[1]}']=v
  out.flush()
  if start%400==0:print(f'Audiobox PQ {min(start+16,len(todo))}/{len(todo)}',flush=True)
pq_rows=[]
for g,rs in groups.items():
 for b in BRANCHES:
  vals=[pq[f"{(r['sample_id'] if b!='clean' else clean_sid[r['source_id']])}::{b}"] for r in rs]
  keys=sorted(set.intersection(*(set(v) for v in vals)))
  means={k:float(np.mean([float(v[k]) for v in vals])) for k in keys if all(isinstance(v[k],(int,float)) for v in vals)}
  pq_rows.append({'group':g,'branch':b,'n_samples':len(rs),'n_sources':len({r['source_id'] for r in rs}),'scores':means})
atomic_json(OUT/'audiobox_pq_summary.json',{'protocol':'Upstream initialize_predictor/forward API, all variants, grouped by manifest; clean scored once per source','rows':pq_rows})
versions={}
for pkg in ['numpy','scipy','laion-clap','audiobox-aesthetics','torch']:
 try:versions[pkg]=__import__('importlib.metadata').metadata.version(pkg)
 except Exception:pass
atomic_json(OUT/'status.json',{'status':'complete','samples':1400,'sources':200,'variants_per_source':7,'all_audio_hashes_match':True,'fad_clap':'complete','audiobox_pq':'complete','fad_scope':'global within group, no shard averaging','human_listening':'pending','packages':versions,'gpu':torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'})
print('All metrics complete',flush=True)
