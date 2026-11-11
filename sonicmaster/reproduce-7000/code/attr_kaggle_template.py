"""Score Table 1-2 attributes on existing audio; RUN and SCORER_BUNDLE prepended."""
import ast,base64,hashlib,json,os,signal,subprocess,sys,time,zlib
from pathlib import Path
os.environ['NUMBA_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('attribute metric cap')))
signal.alarm(RUN['cap_seconds'])
subprocess.run([sys.executable,'-m','pip','install','-q','numpy==2.1.3','scipy==1.16.3',
 'librosa==0.11.0','soundfile==0.14.0','scikit-image==0.25.2'],check=True)
import numpy as np,librosa,soundfile as sf
from scipy.signal import stft
from scipy.spatial.distance import cosine,euclidean
OUT=Path('/kaggle/working/sonicmaster_7000_attributes');OUT.mkdir(parents=True,exist_ok=True)
START=time.time()
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  while block:=f.read(4*1024*1024):h.update(block)
 return h.hexdigest()
def save(name,obj):
 p=OUT/name;t=p.with_suffix(p.suffix+'.part')
 t.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False),encoding='utf-8');os.replace(t,p)
bundle=json.loads(zlib.decompress(base64.b64decode(SCORER_BUNDLE)))
upstream=bundle['evaluate_control_multiple_degs_mass.py']
assert hashlib.sha256(upstream.encode()).hexdigest()==RUN['upstream_sha256']
tree=ast.parse(upstream);functions=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
ns=dict(np=np,librosa=librosa,sf=sf,stft=stft,cosine=cosine,euclidean=euclidean,
        SR=44100,sr=44100,fs=44100)
exec(compile(ast.Module(body=functions,type_ignores=[]),'upstream_attributes','exec'),ns)
evaluate=ns['evaluate_sample'];load_audio=ns['load_audio']
def error(d,v):
 key='cosine_abs_error_after' if d in ('mic','xband') else 'msd_abs_error_after' if d in ('small','big','mix','real') else 'abs_error_after'
 return float(v[key])*(1000 if d=='clip' else 1)
attrs=['clarity','boom','airy','bright','dark','mud','warm','vocal','mic','xband',
       'comp','punch','small','big','mix','real','clip','volume','stereo']
t=np.arange(44100*2)/44100;x=.15*np.sin(2*np.pi*440*t)*(1+.4*np.sin(2*np.pi*3*t))+.02*np.sin(2*np.pi*7000*t)
stereo=np.stack([x,.8*x],axis=1)
checks=evaluate(x,x,x,attrs,stereo,stereo,stereo)
assert all(abs(error(d,v))<1e-8 for d,v in checks.items())
stages=[p for p in Path('/kaggle/input').rglob('stage_manifest.json') if p.parent.name=='run7000_stage']
receipts=[p for p in Path('/kaggle/input').rglob('receipts.json') if p.parent.name=='run7000_production']
assert len(stages)==len(receipts)==1
sp=stages[0];rp=receipts[0]
assert sha(sp)==RUN['stage_manifest_sha256'] and sha(rp)==RUN['receipts_sha256']
stage=json.loads(sp.read_text());records=json.loads(rp.read_text());cases=json.loads((sp.parent/'cases.json').read_text())
assert len(cases)==len(records)==RUN['full_shard_count']
assert stage['shard']==RUN['shard'] and stage['cases_sha256']==RUN['case_sha256']
assert [c['sample_id'] for c in cases]==RUN['sample_ids']
assets={(a['sample_id'],a['branch']):a for a in stage['assets']}
record={r['sample_id']:r for r in records}
rows=[]
for index,c in enumerate(cases[:RUN['limit']]):
 sid=c['sample_id'];src=c['source_id'];specs=c['degradations_specifics']
 assert 1<=len(specs)<=3 and set(specs).issubset(attrs)
 files={}
 for branch,identity in (('input',sid),('clean',src)):
  a=assets[identity,branch];files[branch]=(sp.parent/a['file'],a['sha256'])
 for branch in ('vae','sonicmaster'):
  a=record[sid]['files'][branch];files[branch]=(rp.parent/a['file'],a['sha256'])
 for branch,(path,digest) in files.items():
  assert sha(path)==digest,(sid,branch)
  info=sf.info(path);assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
 audio={branch:load_audio(str(path),mono=False) for branch,(path,_) in files.items()}
 mono={branch:np.mean(y,axis=1) for branch,y in audio.items()}
 values={}
 for branch in ('input','vae','sonicmaster'):
  details=evaluate(mono['clean'],mono['input'],mono[branch],specs,
   audio['clean'],audio['input'],audio[branch])
  values[branch]={d:error(d,v) for d,v in details.items()}
  assert set(values[branch])==set(specs)
  assert all(np.isfinite(v) for v in values[branch].values())
 rows.append({'sample_id':sid,'source_id':src,'group':{1:'Single',2:'Double',3:'Triple'}[len(specs)],
  'attributes':specs,'hashes':{b:d for b,(_,d) in files.items()},'values':values})
 if index%5==0:print('attributes',index+1,'/',RUN['limit'],flush=True)
 if index%25==24:save('partial.json',{'shard':RUN['shard'],'rows':rows})
save('per_sample.json',{'shard':RUN['shard'],'plan_sha256':RUN['plan_sha256'],
 'upstream_sha256':RUN['upstream_sha256'],'stage_manifest_sha256':RUN['stage_manifest_sha256'],
 'receipts_sha256':RUN['receipts_sha256'],'rows':rows})
save('status.json',{'status':'complete','shard':RUN['shard'],'samples':len(rows),
 'attribute_pairs':sum(len(r['attributes']) for r in rows),'seconds':time.time()-START,
 'upstream_sha256':RUN['upstream_sha256'],'plan_sha256':RUN['plan_sha256']})
print('COMPLETE',RUN['shard'],len(rows),flush=True)
signal.alarm(0)
