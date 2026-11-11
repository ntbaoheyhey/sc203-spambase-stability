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
