"""Score already-produced audio on Kaggle; RUN is prepended by the launcher."""
import hashlib, json, os, signal, subprocess, sys, time
from pathlib import Path

os.environ['NUMBA_NUM_THREADS']='1'
os.environ['OPENBLAS_NUM_THREADS']='1'
signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError('metric cap')))
signal.alarm(RUN['cap_seconds'])
subprocess.run([sys.executable,'-m','pip','install','-q','numpy==2.1.3','scipy==1.16.3',
                'librosa==0.11.0','soundfile==0.14.0','scikit-image==0.25.2'],check=True)
import numpy as np
import librosa, soundfile as sf
from skimage.metrics import structural_similarity as ssim

out=Path('/kaggle/working/sonicmaster_7000_kl_ssim');out.mkdir(parents=True,exist_ok=True)
start=time.time()
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  while block:=f.read(4*1024*1024): h.update(block)
 return h.hexdigest()
def save(name,obj):
 p=out/name;t=p.with_suffix(p.suffix+'.part')
 t.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf-8');os.replace(t,p)
def logmel(y):
 return librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=44100,n_fft=2048,hop_length=512,n_mels=128),ref=np.max)
def metric(m,clean):
 shape=(min(m.shape[0],clean.shape[0]),min(m.shape[1],clean.shape[1]))
 a=m[:shape[0],:shape[1]];b=clean[:shape[0],:shape[1]]
 an=(a-a.min())/(a.max()-a.min()+1e-8)
 bn=(b-b.min())/(b.max()-b.min()+1e-8)
 p=np.mean(a,axis=1);q=np.mean(b,axis=1)
 p=p/(np.sum(p)+1e-10);q=q/(np.sum(q)+1e-10)
 return {'ssim':float(ssim(an,bn,data_range=1.0)),
         'kl_x1000':float(np.sum(p*np.log((p+1e-10)/(q+1e-10)))*1000)}

stages=[p for p in Path('/kaggle/input').rglob('stage_manifest.json') if p.parent.name=='run7000_stage']
receipts=[p for p in Path('/kaggle/input').rglob('receipts.json') if p.parent.name=='run7000_production']
assert len(stages)==len(receipts)==1,(len(stages),len(receipts))
sp=stages[0];rp=receipts[0]
assert sha(sp)==RUN['stage_manifest_sha256'] and sha(rp)==RUN['receipts_sha256']
stage=json.loads(sp.read_text());records=json.loads(rp.read_text());cases=json.loads((sp.parent/'cases.json').read_text())
assert len(cases)==len(records)==RUN['full_shard_count']
assert stage['shard']==RUN['shard'] and stage['cases_sha256']==RUN['case_sha256']
assert [c['sample_id'] for c in cases]==RUN['sample_ids']
assert {r['sample_id'] for r in records}==set(RUN['sample_ids'])
assets={(a['sample_id'],a['branch']):a for a in stage['assets']}
record={r['sample_id']:r for r in records}
rows=[];clean_cache={}
for index,c in enumerate(cases[:RUN['limit']]):
 sid=c['sample_id'];src=c['source_id']
 files={}
 for branch,identity in (('input',sid),('clean',src)):
  a=assets[identity,branch];files[branch]=(sp.parent/a['file'],a['sha256'])
 for branch in ('vae','sonicmaster'):
  a=record[sid]['files'][branch];files[branch]=(rp.parent/a['file'],a['sha256'])
 for branch,(path,digest) in files.items():
  assert sha(path)==digest,(sid,branch)
  info=sf.info(path)
  assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
 wave={branch:sf.read(path)[0] for branch,(path,_) in files.items()}
 common=min(map(len,wave.values()))
 assert common==1320960,(sid,common)
 if src not in clean_cache:
  clean_cache[src]=logmel(np.mean(wave['clean'][:common],axis=1))
 ref=clean_cache[src]
 values={b:metric(logmel(np.mean(wave[b][:common],axis=1)),ref) for b in ('input','vae','sonicmaster')}
 assert all(np.isfinite(v) for z in values.values() for v in z.values())
 rows.append({'sample_id':sid,'source_id':src,'group':{1:'Single',2:'Double',3:'Triple'}[len(c['degradations'])],
              'common_frames':common,'hashes':{b:d for b,(_,d) in files.items()},'values':values})
 if index%10==0: print('scored',index+1,'/',RUN['limit'],flush=True)
 if index%25==24: save('partial.json',{'shard':RUN['shard'],'rows':rows})
save('per_sample.json',{'shard':RUN['shard'],'plan_sha256':RUN['plan_sha256'],
     'stage_manifest_sha256':RUN['stage_manifest_sha256'],'receipts_sha256':RUN['receipts_sha256'],
     'protocol':'44.1kHz log-mel 2048/512/128; min common frames; independent minmax SSIM; KL(output,clean); no gain or lag alignment',
     'rows':rows})
save('status.json',{'status':'complete','shard':RUN['shard'],'samples':len(rows),
     'seconds':time.time()-start,'plan_sha256':RUN['plan_sha256']})
print('COMPLETE',RUN['shard'],len(rows),flush=True)
signal.alarm(0)
