"""Independent CPU metric replay for the preregistered random 5% source sample."""
import argparse,gc,hashlib,math,os,random
from pathlib import Path
import numpy as np
import torch
import librosa
from sonic_refine.common import read_json,write_json,sha,digest,now
from sonic_v8.audio_io import load_audio
from sonic_v8.independent import paired,attributes
SAMPLES=1320960


def run(a):
    assert not torch.cuda.is_available(), 'CPU verification requires a CPU-only session'
    torch.set_num_threads(2)
    spec=read_json(a.evidence/'spec.json');selection=read_json(a.selection)
    rows=[r for r in spec['rows'] if r['id'] in selection['ids']]
    assert rows
    a.out.mkdir(parents=True,exist_ok=True)
    checks=[];maxima={};failures=[]
    def compare(clip,role,key,actual,expected,tolerance):
        if actual is None or expected is None:
            error=0.0 if actual is expected else None
        else:error=float(np.max(np.abs(np.asarray(actual,dtype=np.float64)-np.asarray(expected,dtype=np.float64))))
        ok=error is not None and np.isfinite(error) and error<=tolerance
        checks.append({'id':clip,'role':role,'metric':key,'abs_error':error,'tolerance':tolerance,'ok':bool(ok)})
        if error is not None:maxima[key]=max(maxima.get(key,0),error)
        if not ok:failures.append(checks[-1])
    def audio(row,role):
        if role=='baseline':
            receipt=read_json(a.evidence/'baseline'/row['id']/'receipt.json')
            p=a.evidence/'baseline'/row['id']/'audio.npy';assert sha(p)==receipt['output_sha256']
            return np.load(p,allow_pickle=False)
        return load_audio(a.inputs/'audio'/row['id']/(role+'.flac'))[:,:SAMPLES]
    for row in rows:
        target=audio(row,'target')
        for role in ['baseline','input','target']:
            wave=audio(row,role);ref=read_json(a.evidence/'metrics'/role/(row['id']+'.json'))
            assert ref['identity_sha256']==spec['identity_sha256']
            assert digest({'shape':list(wave.shape),'pcm_sha256':hashlib.sha256(wave.tobytes()).hexdigest()})==ref['waveform_sha256']
            v=paired(wave,target);v['attributes']=attributes(wave,target,row['specifics'])
            for key,value in v.items():
                if key=='attributes':
                    for k,value in value.items():compare(row['id'],role,'attribute_'+k,value,ref['metrics']['attributes'][k],1e-10 if k=='clip' else 1e-7)
                else:compare(row['id'],role,key,value,ref['metrics'][key],1e-10 if key=='kl' else 1e-7)
        print('paired',row['id'],flush=True)
    write_json(a.out/'paired-replay.json',{'utc':now(),'status':'verified' if not failures else 'mismatch','checks':checks,'max_errors':maxima,'failures':failures,'n_sources':len(rows),'selection_sha256':sha(a.selection)})
    pins=read_json(a.metric_assets/'model-pins.json');checkpoints={p['repo']:a.metric_assets/p['path'] for p in pins if 'filename' in p}
    for p in pins:
        if 'sha256' in p:assert sha(a.metric_assets/p['path'])==p['sha256']
    def mono(wave):return librosa.resample(np.mean(np.asarray(wave,dtype=np.float32),axis=0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
    import laion_clap
    for kind,arch in [('v5','HTSAT-base'),('original','HTSAT-tiny')]:
        model=laion_clap.CLAP_Module(enable_fusion=False,amodel=arch,device='cpu')
        checkpoint=checkpoints['lukewys/laion_clap'] if kind=='v5' else a.inputs/'630k-audioset-best.pt'
        if kind=='original':assert sha(checkpoint)==spec['original_clap_sha256']
        model.load_ckpt(str(checkpoint),verbose=False);model.eval().requires_grad_(False)
        for row in rows:
            for role in ['baseline','input','target']:
                wave=mono(audio(row,role))
                if kind=='v5':
                    crops=np.zeros((3,480000),dtype=np.float32)
                    for j in range(3):
                        z=wave[j*480000:(j+1)*480000];crops[j,:len(z)]=z
                    with torch.inference_mode():emb=np.asarray(model.get_audio_embedding_from_data(crops,use_tensor=False),dtype=np.float64)
                    emb=(emb/np.linalg.norm(emb,axis=1,keepdims=True)).mean(0)
                    folder=a.evidence/'metrics'/role
                else:
                    seed=int(digest([8203,row['id']])[:8],16);np.random.seed(seed);random.seed(seed);torch.manual_seed(seed)
                    with torch.inference_mode():emb=model.get_audio_embedding_from_data([wave],use_tensor=False)[0]
                    folder=a.evidence/'original_clap'/role
                ref=read_json(folder/(row['id']+'.json'));p=folder/(row['id']+'.npy');assert sha(p)==ref['embedding_sha256']
                compare(row['id'],role,'embedding_'+kind,emb,np.load(p,allow_pickle=False),1e-4)
            print(kind,row['id'],flush=True)
        del model;gc.collect()
    from audiobox_aesthetics.infer import initialize_predictor
    os.environ['TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD']='1'
    pq=initialize_predictor(str(checkpoints['facebook/audiobox-aesthetics']))
    os.environ.pop('TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD',None)
    pq.model.precision=torch.float32;pq.model.enable_autocast=False;pq.model.eval().requires_grad_(False)
    for row in rows:
        for role in ['baseline','input','target']:
            wave=torch.as_tensor(mono(audio(row,role))).reshape(1,-1)
            with torch.inference_mode():value=float(pq.forward([{'path':wave,'sample_rate':48000}])[0]['PQ'])
            compare(row['id'],role,'pq',value,read_json(a.evidence/'metrics'/role/(row['id']+'.json'))['metrics']['pq'],1e-4)
        print('pq',row['id'],flush=True)
    write_json(a.out/'replay.json',{'utc':now(),'status':'verified' if not failures else 'mismatch','checks':checks,'max_errors':maxima,'failures':failures,'n_sources':len(rows),'selection_sha256':sha(a.selection),'spec_sha256':sha(a.evidence/'spec.json'),'device':'cpu','metric_manifest_sha256':sha(a.metric_assets/'manifest.json')})

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ['evidence','inputs','metric-assets','selection','out']:p.add_argument('--'+arg,type=Path,required=True)
    run(p.parse_args())
