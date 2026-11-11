"""Kaggle GPU metric worker. A prep script prepends a locked RUN dict."""
import os,sys,subprocess,time,json,hashlib,signal
from pathlib import Path
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('Metric script cap reached')))
signal.alarm(RUN['cap_seconds'])
subprocess.run([sys.executable,'-m','pip','install','-q','numpy==1.26.4','scipy==1.14.1',
                'laion-clap==1.1.7','audiobox-aesthetics==0.0.4'],check=True)
import numpy as np
import soundfile as sf
OUT=Path('/kaggle/working/sonicmaster_7000_fad_pq_shard');OUT.mkdir(parents=True,exist_ok=True)
START=time.time()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  while block:=f.read(4*1024*1024):h.update(block)
 return h.hexdigest()
def save(name,obj):
 path=OUT/name;tmp=path.with_suffix(path.suffix+'.part')
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 os.replace(tmp,path)
def save_npz(path,obj):
 tmp=path.with_suffix('.npz.part')
 with tmp.open('wb') as f:np.savez_compressed(f,**obj)
 os.replace(tmp,path)
stages=[p for p in Path('/kaggle/input').rglob('stage_manifest.json') if p.parent.name=='run7000_stage']
receipts=[p for p in Path('/kaggle/input').rglob('receipts.json') if p.parent.name=='run7000_production']
assert len(stages)==len(receipts)==1,(len(stages),len(receipts))
sp=stages[0];rp=receipts[0]
assert sha(sp)==RUN['stage_manifest_sha256']
assert sha(rp)==RUN['receipts_sha256']
stage=json.loads(sp.read_text());records=json.loads(rp.read_text());cases=json.loads((sp.parent/'cases.json').read_text())
assert len(cases)==len(records)==RUN['full_shard_count']
assert stage['shard']==RUN['shard'] and stage['cases_sha256']==RUN['case_sha256']
assert [c['sample_id'] for c in cases]==RUN['sample_ids']
assert {r['sample_id'] for r in records}==set(RUN['sample_ids'])
cases=cases[:RUN['limit']];record={r['sample_id']:r for r in records}
assets={(a['sample_id'],a['branch']):a for a in stage['assets']}
paths={};expected={};clean_sid={}
for c in cases:
 sid=c['sample_id'];src=c['source_id'];clean_sid.setdefault(src,sid)
 for b,identity in [('input',sid),('clean',src)]:
  p=sp.parent/assets[identity,b]['file'];paths[sid,b]=p;expected[sid,b]=assets[identity,b]['sha256']
 for b in ('vae','sonicmaster'):
  detail=record[sid]['files'][b]
  p=rp.parent/detail['file'];paths[sid,b]=p;expected[sid,b]=detail['sha256']
for sid in clean_sid.values():
 src=next(c['source_id'] for c in cases if c['sample_id']==sid)
 paths[src,'clean']=paths[sid,'clean'];expected[src,'clean']=expected[sid,'clean']
checks=[]
for (key,p) in paths.items():
 h=sha(p)
 assert h==expected[key],('hash',key)
 info=sf.info(p)
 assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
 checks.append({'key':list(key),'sha256':h,'frames':info.frames})
save('audio_verification.json',{'shard':RUN['shard'],'samples':len(cases),'files':len(checks),
     'all_hashes_match':True,'stage_manifest_sha256':RUN['stage_manifest_sha256'],
     'receipts_sha256':RUN['receipts_sha256']})
save('cases.json',cases)
print('verified audio',len(checks),flush=True)
import torch,laion_clap
from laion_clap import CLAP_Module
clap=CLAP_Module(enable_fusion=False);clap.load_ckpt();clap.eval()
requests=[(src,'clean',paths[src,'clean']) for src in clean_sid]
for b in ('input','vae','sonicmaster'):
 requests.extend((c['sample_id'],b,paths[c['sample_id'],b]) for c in cases)
ep=OUT/'clap_embeddings.npz';emb={}
if ep.exists():
 z=np.load(ep,allow_pickle=False);emb={k:z[k] for k in z.files}
for start in range(0,len(requests),32):
 batch=[x for x in requests[start:start+32] if f'{x[0]}::{x[1]}' not in emb]
 if batch:
  arr=clap.get_audio_embedding_from_filelist([str(x[2]) for x in batch],use_tensor=False)
  assert len(arr)==len(batch)
  for x,v in zip(batch,arr):emb[f'{x[0]}::{x[1]}']=np.asarray(v,dtype=np.float64)
  save_npz(ep,emb)
 if start%320==0:print('CLAP',min(start+32,len(requests)),len(requests),flush=True)
assert len(emb)==len(requests)
print('CLAP complete',flush=True)
del clap
from audiobox_aesthetics.infer import initialize_predictor
predictor=initialize_predictor()
pq_path=OUT/'pq_records.jsonl';done=set()
if pq_path.exists():
 for line in pq_path.open(encoding='utf-8'):
  rec=json.loads(line);done.add((rec['sample_id'],rec['branch']))
score_requests=[(sid,'clean',paths[src,'clean'],src) for src,sid in clean_sid.items()]
for b in ('input','vae','sonicmaster'):
 score_requests.extend((c['sample_id'],b,paths[c['sample_id'],b],c['source_id']) for c in cases)
with pq_path.open('a',encoding='utf-8') as out:
 todo=[x for x in score_requests if (x[0],x[1]) not in done]
 for start in range(0,len(todo),16):
  batch=todo[start:start+16]
  result=predictor.forward([{'path':str(x[2])} for x in batch])
  assert len(result)==len(batch)
  for x,score in zip(batch,result):
   assert isinstance(score,dict) and score
   score={k:float(v) for k,v in score.items()}
   assert all(np.isfinite(v) for v in score.values())
   out.write(json.dumps({'sample_id':x[0],'source_id':x[3],
                         'branch':x[1],'scores':score})+'\n')
  out.flush()
  if start%160==0:print('PQ',min(start+16,len(todo)),len(todo),flush=True)
assert sum(1 for _ in pq_path.open(encoding='utf-8'))==len(score_requests)
save('status.json',{'status':'complete','shard':RUN['shard'],'samples':len(cases),
     'sources':len(clean_sid),'clap_embeddings':len(emb),'pq_records':len(score_requests),
     'plan_sha256':RUN['plan_sha256'],'script_seconds':time.time()-START,
     'packages':{'numpy':'1.26.4','scipy':'1.14.1','laion-clap':'1.1.7','audiobox-aesthetics':'0.0.4'}})
print('COMPLETE',RUN['shard'],len(cases),flush=True)
signal.alarm(0)
