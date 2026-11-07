"""Audit fixed pilot candidates from PCM, with independent FFT/SSIM formulae."""
from continuation_common import *
import io, math
import numpy as np
import soundfile as sf
import librosa
from scipy.ndimage import uniform_filter

B1=P('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel')
EV=P('outputs/v7b_20261107T042646Z/blend-a1/download/outputs/v7b_20261107T042646Z/blend-a1/result')
ALPHAS=[0,.25,.5,.75,1,1.25]

def selection():
    rows=read(OUT/'pilot-rows.json')
    selected=sorted(np.random.default_rng(11203).choice(64,4,replace=False).tolist())
    return [rows[i] for i in selected]

def waves(row):
    key=row['id'];known=read(OUT/'pilot-inputs.json')['files']
    ip=B1/'audio'/key/'input.flac';bp=B1/'baseline'/key/'audio.npy';tp=B1/'audio'/key/'target.flac'
    assert sha(ip)==known[str(ip)] and sha(bp)==known[str(bp)]
    target_receipt=read(B1/'metrics/target'/(key+'.json'))
    assert sha(tp)==target_receipt['target_sha256']
    inp,sr=sf.read(ip,dtype='float32',always_2d=True);target,tr=sf.read(tp,dtype='float32',always_2d=True)
    assert sr==tr==44100
    return inp.T[:,:1320960],np.load(bp,allow_pickle=False),target.T[:,:1320960]

def candidate(inp,base,alpha,row):
    wave=inp+np.float32(alpha)*(base-inp)
    receipt=EV/('alpha_'+str(alpha))/(row['id']+'.json')
    assert sha(receipt)==read(OUT/'pilot-inputs.json')['files'][str(receipt)]
    buf=io.BytesIO();np.save(buf,wave,allow_pickle=False)
    assert hashlib.sha256(buf.getvalue()).hexdigest()==read(receipt)['audio_npy_sha256']
    return wave,receipt

def magnitude(wave,size):
    padded=np.pad(np.asarray(wave,dtype=np.float64),((0,0),(size//2,size//2)),mode='reflect')
    frames=np.lib.stride_tricks.sliding_window_view(padded,size,axis=1)[:,::size//4,:]
    win=.5-.5*np.cos(2*np.pi*np.arange(size)/size)
    return np.abs(np.fft.rfft(frames*win,axis=-1)).transpose(0,2,1)

def independent_ssim(a,b):
    # Shared mel primitive only. SSIM is independently evaluated from its local moments.
    images=[]
    for wave in [a,b]:
        m=librosa.feature.melspectrogram(y=wave.astype(np.float32).mean(0),sr=44100,n_fft=2048,hop_length=512,n_mels=128)
        m=librosa.power_to_db(m,ref=np.max);images.append((m-m.min())/(m.max()-m.min()+1e-8))
    x,y=images;ux,uy=uniform_filter(x,7),uniform_filter(y,7)
    vx=49/48*(uniform_filter(x*x,7)-ux*ux)
    vy=49/48*(uniform_filter(y*y,7)-uy*uy)
    cov=49/48*(uniform_filter(x*y,7)-ux*uy)
    s=((2*ux*uy+.01**2)*(2*cov+.03**2))/((ux*ux+uy*uy+.01**2)*(vx+vy+.03**2))
    return float(np.mean(s[3:-3,3:-3],dtype=np.float64))

def paired(a,b):
    loss=[];out={'mel_ssim':independent_ssim(a,b)}
    for size in [512,1024,2048]:
        x,y=magnitude(a,size),magnitude(b,size)
        for c in range(2):
            u,v=np.maximum(x[c],1e-7),np.maximum(y[c],1e-7)
            loss.append((np.sqrt(np.sum((u-v)**2)/np.sum(v*v))+np.mean(np.abs(np.log(u)-np.log(v))))/2)
        if size==2048:
            out['lsd']=float(np.sqrt(np.mean((10*np.log10(np.maximum(x*x,1e-10))-10*np.log10(np.maximum(y*y,1e-10)))**2,axis=1)).mean())
    out['mr_stft']=math.fsum(loss)/6
    x,y=[w.astype(np.float64) for w in [a,b]];x=(x-x.mean(1,keepdims=True)).ravel();y=(y-y.mean(1,keepdims=True)).ravel()
    if np.array_equal(a,b):out['si_sdr']=100.
    else:
        projection=y*(np.sum(x*y)/(np.sum(y*y)+1e-12))
        out['si_sdr']=min(100.,float(10*np.log10((np.sum(projection**2)+1e-12)/(np.sum((x-projection)**2)+1e-12))))
    return out

def main():
    ctx=begin('waveform_independent','scripts/v12/independent_waveform.py',600);mutex=guard();rows=selection()
    plan={'utc':now(),'seed':11203,'source_ids':[r['source_id'] for r in rows],'source_fraction':4/64,'candidates':24,'candidate_fraction':24/384,'target_checks':4,'metric_tolerance':1e-7,'learned_metric_tolerance':1e-4,'tolerance_source':artifact('src/sonic_v8/cpu_replay.py'),'scope':'audit only; no new selection or heldout; fixed four sources, all six alpha and target','implementation':'direct framed FFT, local SSIM moments, vector projection; shared librosa mel primitive'}
    put(CONT/'waveform-audit-plan.json',plan);checks=[]
    for row in rows:
        stop();inp,base,target=waves(row)
        jobs=[(str(a),*candidate(inp,base,a,row)) for a in ALPHAS]
        jobs.append(('target',target,B1/'metrics/target'/(row['id']+'.json')))
        for role,wave,receipt in jobs:
            stop();actual=paired(wave,target);expected=read(receipt)['metrics'];errors={m:abs(v-expected[m]) for m,v in actual.items()}
            result={'source_id':row['source_id'],'role':role,'expected':artifact(receipt),'actual':actual,'abs_error':errors,'pass':max(errors.values())<=1e-7}
            put(CONT/('waveform-check-'+row['id']+'-'+role+'.json'),result);checks.append(result)
            print('waveform',row['id'],role,'max_error',max(errors.values()),flush=True)
            if not result['pass']:
                put(CONT/'waveform-audit-blocker.json',{'utc':now(),'result':result,'action':'stop audit; preserve all original metrics'})
                raise RuntimeError('waveform metric mismatch')
    result={'utc':now(),'status':'PASS','waveforms':len(checks),'metric_values':len(checks)*4,'source_fraction':4/64,'candidate_fraction':24/384,'max_errors':{m:max(r['abs_error'][m] for r in checks) for m in checks[0]['actual']},'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'checks':checks}
    put(CONT/'waveform-audit.json',result);record(ctx,'continuation_waveform_audit',plan,[CONT/'waveform-audit.json',CONT/'waveform-audit-plan.json'],parent='v12_pilot_inputs')
    print('DONE reference metric audit',result['metric_values'],flush=True)

if __name__=='__main__':
    logged('waveform_independent')
    try:main()
    except Exception:traceback.print_exc();raise SystemExit(1)
