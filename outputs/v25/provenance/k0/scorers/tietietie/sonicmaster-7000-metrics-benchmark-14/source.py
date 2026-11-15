RUN={'shard': 0, 'cap_seconds': 3600, 'plan_sha256': 'a1cecf0f5284bb6bb8a701adbfb9e74444281b86d8b8b22380e890146b50d30a', 'sample_ids': ['1075608_deg1', '1075608_deg2', '1075608_deg3', '1075608_deg4', '1075608_deg5', '1075608_deg6', '1075608_deg7', '1419792_deg1', '1419792_deg2', '1419792_deg3', '1419792_deg4', '1419792_deg5', '1419792_deg6', '1419792_deg7'], 'input_zip_sha256': '1cae2be426a26eb35e3a77a83e4ea69dd529ddf6830c0b9140d209767e085847', 'cases_sha256': '1e7c5440c04cc9b99dc813c9a0fd84cda14bd85b52f03a52b28cb24f1c5322af', 'audio_provenance_sha256': '98aa3b92c895c08481161f516f16f88964b28520c94bf2912c0c17e036e5ec5f', 'receipts_sha256': '81e25e5062bfd894dbc78b0b11d41b9fb967e7a88b8e13cbbdf0ff04529de9fd'}
"""Kaggle benchmark14 PQ/CLAP worker. Prep script prepends RUN and scoring tail."""
import os,sys,subprocess,time,json,hashlib,signal,zipfile,stat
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
 tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,path)
def save_npz(path,obj):
 tmp=path.with_suffix('.npz.part')
 with tmp.open('wb') as f:np.savez_compressed(f,**obj)
 os.replace(tmp,path)
archives=list(Path('/kaggle/input').rglob('benchmark14_stage.zip'))
assert len(archives)<=1
if archives:
 archive=archives[0]
 assert sha(archive)==RUN['input_zip_sha256']
 unpack=Path('/kaggle/working/verified_benchmark_input');unpack.mkdir()
 with zipfile.ZipFile(archive) as z:
  members=z.infolist();assert len(members)==34 and z.testzip() is None
  for m in members:
   destination=(unpack/m.filename).resolve()
   assert destination.is_relative_to(unpack.resolve()) and not stat.S_ISLNK(m.external_attr>>16)
   assert m.filename.startswith('run7000_benchmark_stage/') and not m.is_dir()
  z.extractall(unpack)
 stage=unpack/'run7000_benchmark_stage'
else:
 found=list(Path('/kaggle/input').rglob('run7000_benchmark_stage/status.json'))
 assert len(found)==1
 stage=found[0].parent
assert sha(stage/'cases.json')==RUN['cases_sha256']
assert sha(stage/'audio_provenance.json')==RUN['audio_provenance_sha256']
cases=json.loads((stage/'cases.json').read_text());assert len(cases)==14
assert [c['id'] for c in cases]==RUN['sample_ids']
assets=json.loads((stage/'audio_provenance.json').read_text())
asset={(a['sample_id'],a['branch']):a for a in assets}
receipts=list(Path('/kaggle/input').rglob('run7000_benchmark/baseline_receipts.json'))
assert len(receipts)==1
rp=receipts[0];assert sha(rp)==RUN['receipts_sha256']
records=json.loads(rp.read_text());assert len(records)==14
record={r['sample_id']:r for r in records}
assert set(record)==set(RUN['sample_ids'])
paths={};expected={};clean_sid={}
for c in cases:
 sid=c['id'];src=sid.split('_')[0];clean_sid.setdefault(src,sid)
 for b in ('input','clean'):
  p=stage/'audio'/f'{sid}_{b}.wav'
  paths[sid,b]=p;expected[sid,b]=asset[sid,b]['wav_sha256']
 for b in ('vae','sonicmaster'):
  name=f'{sid}_{b}.wav';p=rp.parent/'baseline_audio'/name
  paths[sid,b]=p;expected[sid,b]=record[sid]['hashes'][name]
for src,sid in clean_sid.items():
 paths[src,'clean']=paths[sid,'clean'];expected[src,'clean']=expected[sid,'clean']
checks=[]
for key,p in paths.items():
 h=sha(p);assert h==expected[key],('hash',key)
 info=sf.info(p);assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
 checks.append({'key':list(key),'sha256':h,'frames':info.frames})
save('audio_verification.json',{'shard':0,'samples':14,'files':len(checks),
 'all_hashes_match':True,'cases_sha256':RUN['cases_sha256'],
 'audio_provenance_sha256':RUN['audio_provenance_sha256'],
 'receipts_sha256':RUN['receipts_sha256']})
normalized=[{'sample_id':c['id'],'source_id':c['id'].split('_')[0]} for c in cases]
save('cases.json',normalized)
cases=normalized
print('verified benchmark audio',len(checks),flush=True)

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
