"""Hash-checked existing validation cache; no held-out or remote reads."""
from common import *
import io,importlib.metadata,math
import numpy as np
import soundfile as sf
from scipy.stats import rankdata
V5=P('outputs/v5_panel_20261106T025157Z');V7=P('outputs/v7b_20261107T042646Z')
B1=V5/'b1/download/outputs'/V5.name/'b1/panel';SEED=11203
def versions():return {m:importlib.metadata.version(m) for m in ['numpy','scipy','scikit-learn','optuna','soundfile']}
METRICS=['mel_ssim','mr_stft','lsd','si_sdr','pq']
DIR=np.array([1,-1,-1,1,1]);TH=np.array([.02,.05,.5,1,.10]);ALPHA=np.array([0,.25,.5,.75,1,1.25])
def snap(values,alpha_max):return np.abs(np.asarray(values)[:,None]-ALPHA[ALPHA<=alpha_max]).argmin(axis=1)
def composite(y,weight):
    ranks=np.mean([rankdata(-DIR[m]*y[:,:,m],axis=1,method='average')-1 for m in range(3)],axis=0)/5
    return ranks+weight*np.maximum(0,y[:,4,4,None]-y[:,:,4]-.10)/.10
def features(audio):
    x=np.asarray(audio).mean(axis=0)[::4].astype(float);rms=np.sqrt(np.mean(x*x));peak=np.max(np.abs(x));power=np.abs(np.fft.rfft(x))**2;freq=np.fft.rfftfreq(len(x),4/44100);den=power.sum()+1e-12
    return [rms,peak,peak/(rms+1e-12),np.mean(x[:-1]*x[1:]<0),float(power@freq/den),*[float(power[(freq>=lo)&(freq<hi)].sum()/den) for lo,hi in [(0,200),(200,1000),(1000,4000),(4000,5513)]]]
def load_data():
    spec=read(V7/'blend-a1/spec.json');verification=read(V7/'blend-verification.json');ev=V7/'blend-a1/download'/V7/'blend-a1/result'
    assert verification['status']=='verified' and sha(ev/'summary.json')==verification['summary_sha256']
    rows=spec['rows'];assert len(rows)==64
    foldmap={r['source_id']:r['fold'] for r in read(V11/'split-final.json')['pilot_folds']}
    forbidden={r['source_id'] for r in read(V11/'split-final.json')['rows'] if r['v11_split']=='quarantine_consumed'}
    assert not forbidden & {r['source_id'] for r in rows}
    y=[];emb=[];targets=[];target_metric=[];xs=[];xc=[];hashes={};wavechecks=[]
    attrs=sorted({a for r in rows for a in r['specifics']}|{r['group'] for r in rows})
    sample=set(np.random.default_rng(SEED).choice(384,size=20,replace=False).tolist())
    for i,r in enumerate(rows):
        stop();key=r['id'];yy=[];ee=[]
        for j,a in enumerate(ALPHA):
            role='alpha_'+str(int(a) if a in (0,1) else a)
            # Historical role names preserve Python integer endpoints.
            path=ev/role/(key+'.json');ep=ev/role/(key+'.npy')
            rel=str(path.relative_to(ev));assert sha(path)==verification['files'][rel]
            receipt=read(path);assert sha(ep)==receipt['embedding_sha256']
            yy.append([receipt['metrics'][m] for m in METRICS]);ee.append(np.load(ep,allow_pickle=False));hashes[str(path)]=sha(path);hashes[str(ep)]=sha(ep)
        y.append(yy);emb.append(ee)
        inp_path=B1/'audio'/key/'input.flac';base_path=B1/'baseline'/key/'audio.npy'
        inp=sf.read(inp_path,dtype='float32',always_2d=True)[0].T[:,:1320960];base=np.load(base_path,allow_pickle=False)
        a=features(inp);b=features(base);xs.append(a+b+(np.array(b)-a).tolist());xc.append(np.load(B1/'metrics/input'/(key+'.npy'),allow_pickle=False))
        hashes[str(inp_path)]=sha(inp_path);hashes[str(base_path)]=sha(base_path)
        tr=B1/'metrics/target'/(key+'.json');tp=B1/'metrics/target'/(key+'.npy');tm=read(tr)['metrics'];target_metric.append([100 if tm[m] is None or not np.isfinite(tm[m]) else tm[m] for m in METRICS]);targets.append(np.load(tp,allow_pickle=False));hashes[str(tr)]=sha(tr);hashes[str(tp)]=sha(tp)
        for j in range(6):
            if i*6+j in sample:
                # Independent linear form, float32 expression must preserve the locked recipe.
                wave=inp+np.float32(ALPHA[j])*(base-inp);buf=io.BytesIO();np.save(buf,wave,allow_pickle=False)
                expected=read(ev/('alpha_'+str(int(ALPHA[j]) if ALPHA[j] in (0,1) else ALPHA[j]))/(key+'.json'))['audio_npy_sha256']
                actual=hashlib.sha256(buf.getvalue()).hexdigest();wavechecks.append({'id':key,'alpha':float(ALPHA[j]),'sha256':actual,'matches':actual==expected});assert actual==expected
    put(OUT/'pilot-inputs.json',{'files':hashes,'verification':artifact(V7/'blend-verification.json'),'n_sources':64,'waveform_checks':wavechecks,'fraction':20/384,'folds':{r['source_id']:foldmap[r['source_id']] for r in rows},'feature_definitions':'9 stats for input, output, output-input; mono downsample4; FFT full prefix; raw 512 CLAP input; group/specifics onehot','prompt_vocabulary':attrs,'versions':versions(),'test_read':False})
    prompt=np.array([[float(a in r['specifics'] or a==r['group']) for a in attrs] for r in rows])
    return rows,np.array(y),np.array(emb),np.array(targets),np.array(target_metric),{'spec-stats':np.array(xs),'+CLAP':np.c_[xs,xc],'+prompt':np.c_[xs,prompt]},np.array([foldmap[r['source_id']] for r in rows])
