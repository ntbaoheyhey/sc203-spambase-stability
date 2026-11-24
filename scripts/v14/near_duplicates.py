"""Locked fingerprint and waveform-correlation identity audit, no metric scoring."""
from common import *
import numpy as np
import soundfile as sf
import librosa
from scipy.signal import correlate, correlation_lags
ctx=launch('near-duplicates','scripts/v14/near_duplicates.py');lock=mutex('cpu-worker')
assert read(OUT/'prereg-commit.json')['file']['sha256']==sha(DOCS/'PREREG_v14.md')
dest=OUT/'near-duplicates';dest.mkdir();cache=OUT/'local-only/neardup';cache.mkdir(parents=True)
spl=read('outputs/v11_20261107T134644Z/split-final.json')['rows']
base=Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')
pilot=read('outputs/v7b_20261107T042646Z/blend-a1/spec.json')['rows']
jobs=[(r,V8/'inputs/audio'/r['id']/'target.flac',r['v11_split']) for r in spl]
jobs += [(r,base/'audio'/r['id']/'target.flac','v5_validation') for r in pilot]
put(dest/'plan.json',{'prereg':artifact(DOCS/'PREREG_v14.md'),'items':len(jobs),'cohort_sources':474,'pilot_sources':64,'no_quality_or_test_scoring':True})
features=[]
for i,(row,path,split) in enumerate(jobs):
 stop();audio,sr=sf.read(path,dtype='float32',always_2d=True);assert sr==44100
 mono=audio.mean(1);x=librosa.resample(mono,orig_sr=sr,target_sr=11025,res_type='soxr_hq');rms=float(np.sqrt(np.mean(x*x)))
 zero=bool(np.var(x)==0)
 if not zero:
  x=x/rms
  chroma=librosa.feature.chroma_stft(y=x,sr=11025,n_fft=2048,hop_length=512).mean(1)
  mfcc=librosa.feature.mfcc(y=x,sr=11025,n_mfcc=20,n_fft=2048,hop_length=512).mean(1)
 else:chroma=np.zeros(12);mfcc=np.zeros(20)
 low=librosa.resample(mono,orig_sr=sr,target_sr=4000,res_type='soxr_hq')
 with (cache/(str(i)+'.npy')).open('xb') as f:np.save(f,low,allow_pickle=False)
 rec={'index':i,'source_id':row['source_id'],'id':row['id'],'split':split,'clip_start':row.get('clip_start'),'file':artifact(path),'pcm_sha256':hashlib.sha256(audio.tobytes()).hexdigest(),'zero_variance':zero,'chroma':chroma.tolist(),'mfcc':mfcc.tolist()}
 put(dest/(str(i)+'-fingerprint.json'),rec);features.append(rec)
 if i%40==0:print('fingerprints',i+1,len(jobs),flush=True)
def cosine(a,b):
 a=np.array(a);b=np.array(b);d=np.linalg.norm(a)*np.linalg.norm(b)
 return float(a@b/d) if d else None
pairs=[];exact=[]
for i,a in enumerate(features):
 stop()
 for j,b in enumerate(features[:i]):
  if a['source_id']==b['source_id']:continue
  same=a['pcm_sha256']==b['pcm_sha256'];c=cosine(a['chroma'],b['chroma']);m=cosine(a['mfcc'],b['mfcc'])
  if not same and (a['zero_variance'] or b['zero_variance'] or c is None or m is None or c<.995 or 1-m>.01):continue
  x=np.load(cache/(str(i)+'.npy')).astype(float);y=np.load(cache/(str(j)+'.npy')).astype(float)
  # scipy correlate gives sum x[t] y[t-lag]; overlap energies use exact supports.
  cross=correlate(x,y,mode='full',method='fft');lags=correlation_lags(len(x),len(y),mode='full');keep=np.flatnonzero(np.abs(lags)<=8000)
  cx=np.r_[0,np.cumsum(x*x)];cy=np.r_[0,np.cumsum(y*y)];candidates=[]
  for k in keep:
   lag=int(lags[k]);sx=max(lag,0);sy=max(-lag,0);n=min(len(x)-sx,len(y)-sy)
   if n<80000:continue
   ex=cx[sx+n]-cx[sx];ey=cy[sy+n]-cy[sy];den=np.sqrt(ex*ey)
   if den>0:candidates.append((float(cross[k]/den),lag,sx,sy,n,ex,ey,float(cross[k])))
  if candidates:
   rho,lag,sx,sy,n,ex,ey,xy=min(candidates,key=lambda t:(-abs(t[0]),abs(t[1]),t[1]))
   gain=xy/ex;res=float(np.linalg.norm(gain*x[sx:sx+n]-y[sy:sy+n])/np.sqrt(ey));flag=abs(rho)>=.98 and res<=.20
  else:rho=lag=gain=res=None;flag=same
  pair={'left':i,'right':j,'source_ids':[a['source_id'],b['source_id']],'splits':[a['split'],b['split']],'exact_pcm':same,'chroma_cosine':c,'mfcc_cosine_distance':None if m is None else 1-m,'rho':rho,'lag_samples_4000':lag,'gain':gain,'residual_ratio':res,'flag':bool(flag),'cross_split':a['split']!=b['split']}
  pairs.append(pair)
report={'utc':now(),'status':'complete','items':len(features),'distinct_sources':len({x['source_id'] for x in features}),'candidate_pairs':pairs,'flagged_pairs':sum(x['flag'] for x in pairs),'cross_split_flags':[x for x in pairs if x['flag'] and x['cross_split']],'zero_variance_items':[x['index'] for x in features if x['zero_variance']],'scope':'Identity check only. Mean chroma/MFCC candidate gate can miss pitch/tempo variants, remixes and shifts outside two seconds. No scoring or selection on test.','frozen_selection_exists':Path('FROZEN_SELECTION.json').exists()}
put(dest/'report.json',report)
record(ctx,'v14_near_duplicates',[dest/'plan.json',dest/'report.json'],parameters={'prereg':artifact(DOCS/'PREREG_v14.md'),'sources':538})
print(json.dumps({k:v for k,v in report.items() if k not in ('candidate_pairs','cross_split_flags')}))
