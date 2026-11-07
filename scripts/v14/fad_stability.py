"""Set-level FAD sensitivity; MFCC is diagnostic, CLAP remains flagged."""
from common import *
import csv
import numpy as np
import librosa
import soundfile as sf
from sonic_panel.v7b_analysis import GramFrechet
from scipy import linalg

DEST=OUT/'fad-stability'
BASE=Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')


def independent_fad(a,b):
    """Centered-feature SVD in SciPy, independent from raw-Gram NumPy path.

    Retains the registered PSD cutoffs (embedding dimension); no shared fitting.
    """
    a,b=np.asarray(a,float),np.asarray(b,float)
    da=a-a.mean(0); db=b-b.mean(0); n,d=a.shape
    u,s,_=linalg.svd(da/np.sqrt(n-1),full_matrices=False,lapack_driver='gesvd')
    eps=np.finfo(float).eps*d*10
    keep=s*s>=eps*max(float(np.max(s*s)),1.)
    cross=u[:,keep].T@da@db.T/(n-1)
    t=linalg.svdvals(cross)
    trace=sum(float(v) for v in t if v*v>=eps*max(float(np.max(t*t,initial=0)),1.))
    result=float(np.sum((a.mean(0)-b.mean(0))**2)+(np.sum(da*da)+np.sum(db*db))/(n-1)-2*trace)
    if result < -1e-7: raise ValueError('negative independent FAD')
    return max(result,0.)


def embed(wave):
    mono=librosa.resample(wave.astype(np.float64).mean(0),orig_sr=44100,target_sr=11025,res_type='soxr_hq')
    mfcc=librosa.feature.mfcc(y=mono,sr=11025,n_mfcc=20,n_fft=2048,hop_length=512)
    return np.r_[mfcc.mean(1),mfcc.std(1)]


def main():
    ctx=launch('fad-stability','scripts/v14/fad_stability.py',parameters={'seed':13007,'bootstrap':200,'sizes':[16,24,32,48,64]})
    lock=mutex(); DEST.mkdir()
    mf=read(V12/'pilot-cache-manifest.json')
    for pin in [mf['cache'],mf['rows']]: assert sha(pin['path'])==pin['sha256']
    cache=np.load(mf['cache']['path']); rows=read(mf['rows']['path']); mm={'Copy':[],'SonicMaster':[],'Target':[]}
    audio=[]
    for row in rows:
        stop(); ip=BASE/'audio'/row['id']/'input.flac'; tp=BASE/'audio'/row['id']/'target.flac'; bp=BASE/'baseline'/row['id']/'audio.npy'
        inp,sr=sf.read(ip,dtype='float32',always_2d=True); tar,tr=sf.read(tp,dtype='float32',always_2d=True); assert sr==tr==44100
        for name,w in [('Copy',inp.T[:,:1320960]),('SonicMaster',np.load(bp)),('Target',tar.T[:,:1320960])]:mm[name].append(embed(w))
        audio += [artifact(ip),artifact(tp),artifact(bp)]
    with (DEST/'mfcc-embeddings.npz').open('xb') as f: np.savez_compressed(f,**mm)
    embeddings={'CLAP':{'Copy':cache['emb'][:,0],'SonicMaster':cache['emb'][:,4],'Target':cache['target']},'MFCC':{k:np.array(v) for k,v in mm.items()}}
    raw=[]; summaries=[]; audits=[]; rng=np.random.default_rng(13007)
    for size in [16,24,32,48,64]:
        indices=rng.integers(64,size=(200,size))
        with (DEST/f'indices-{size}.npy').open('xb') as f:np.save(f,indices,allow_pickle=False)
        for kind,es in embeddings.items():
            target=es['Target']; scores={}
            for method in ['Copy','SonicMaster']:
                gf=GramFrechet(es[method],target); values=np.array([gf(ix) for ix in indices]);scores[method]=values
                for j,(ix,v) in enumerate(zip(indices,values)):
                    raw.append(dict(dataset='v5-64',embedding=kind,method=method,n=size,replicate=j,fad=float(v)))
                    if j%20==0:
                        independent=independent_fad(es[method][ix],target[ix]);err=abs(float(v)-independent)
                        audits.append(dict(embedding=kind,method=method,n=size,replicate=j,expected=float(v),independent=independent,abs_error=err,passed=err<=1e-7))
                lo,hi=np.percentile(values,[2.5,97.5]);summaries.append(dict(dataset='v5-64',embedding=kind,method=method,n=size,bootstrap=200,mean=float(values.mean()),median=float(np.median(values)),ci_low=float(lo),ci_high=float(hi),full_64=gf(np.arange(64)),diagnostic_flag='P13 FAIL; CLAP cache mismatch 0.000107280921027' if kind=='CLAP' else 'MFCC diagnostic; not validated perceptual metric'))
            delta=scores['SonicMaster']-scores['Copy'];lo,hi=np.percentile(delta,[2.5,97.5])
            summaries.append(dict(dataset='v5-64',embedding=kind,method='SonicMaster_minus_Copy_paired',n=size,bootstrap=200,mean=float(delta.mean()),median=float(np.median(delta)),ci_low=float(lo),ci_high=float(hi),full_64=GramFrechet(es['SonicMaster'],target)(np.arange(64))-GramFrechet(es['Copy'],target)(np.arange(64)),diagnostic_flag='paired distribution; positive favors Copy; '+('P13 FAIL' if kind=='CLAP' else 'MFCC diagnostic')))
            print(kind,size,'complete',flush=True)
    for name,table in [('replicates.csv',raw),('summary.csv',summaries),('independent.csv',audits)]:
        with (DEST/name).open('x',newline='') as f:w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
    result={'utc':now(),'status':'complete' if all(r['passed'] for r in audits) else 'independent_mismatch','sources':64,'replicate_values':len(raw),'independent_values':len(audits),'fraction':len(audits)/len(raw),'max_error':max(r['abs_error'] for r in audits),'tolerance':1e-7,'failures':sum(not r['passed'] for r in audits),'CLAP_independent_embedding_gate':'FAIL; this audit only checks FAD arithmetic on cached embeddings','MFCC_recipe':'mono11025Hz,soxr_hq,librosaMFCC20,n_fft2048,hop512,mean+populationstd40D,default librosa mel/DCT; no metric replacement','scope':'200 paired source resamples/size with replacement from empirical64-source distribution; sensitivity not a population-bias correction; no per-source FAD','test_read':False,'audio':audio,'versions':{'librosa':librosa.__version__,'numpy':np.__version__}}
    put(DEST/'result.json',result);record(ctx,'v14_fad_stability',[DEST/'result.json',DEST/'mfcc-embeddings.npz'],metrics=list(DEST.glob('*.csv')),status=result['status'])

if __name__=='__main__':main()
