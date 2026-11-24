"""Offline resumable reproduction worker; one frozen inference per registered clip."""
import argparse,gc,os,time,random,importlib.metadata
from pathlib import Path
import numpy as np
import torch
from sonic_refine.common import read_json,read_jsonl,write_json,sha,digest,now
from sonic_refine.data import load_audio
from sonic_panel.b0 import SAMPLES
from sonic_panel.b1 import metric_models,pq_score
from sonic_panel.metrics import clap_embedding,mono_48k
from sonic_refine.backend import SonicMaster
from sonic_refine.offline_assets import resolve_offline_assets
from sonic_v8.metrics import score


def run(a):
    started=time.monotonic();out=a.out;out.mkdir(parents=True,exist_ok=True)
    spec=read_json('spec.json');rows=spec['rows'];identity=spec['identity_sha256']
    assert sha('docs/v8/PREREG_v8.md')==spec['prereg_sha256']
    torch.set_num_threads(2);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    def guard():
        if Path('STOP').exists() or (out/'STOP').exists(): raise InterruptedError('STOP requested')
        if time.monotonic()-started>a.max_seconds: raise TimeoutError('Soft clip boundary reached')
    for rel,h in spec['audio_files'].items():
        if sha(a.inputs/rel)!=h:raise ValueError('Input hash changed '+rel)
    frozen=resolve_offline_assets(runtime=out/'runtime')
    # Frozen adapter needs a runtime path map. It is deleted from exported outputs.
    write_json(out/'runtime-assets.json',frozen)
    model=SonicMaster(out/'runtime-assets.json',seed=0)
    for i,row in enumerate(rows):
        guard();folder=out/'baseline'/row['id'];folder.mkdir(parents=True,exist_ok=True)
        receipt=folder/'receipt.json'
        if receipt.exists():
            p=read_json(receipt);assert p['identity_sha256']==identity and sha(folder/'audio.npy')==p['output_sha256'];continue
        audio=load_audio(a.inputs/'audio'/row['id']/'input.flac')
        waveform,embedding,roundtrip,timing=model(audio,row['prompt'])
        np.save(folder/'audio.npy',waveform,allow_pickle=False);np.save(folder/'roundtrip.npy',roundtrip,allow_pickle=False)
        write_json(receipt,{'utc':now(),'id':row['id'],'source_id':row['source_id'],'identity_sha256':identity,'output_sha256':sha(folder/'audio.npy'),'roundtrip_sha256':sha(folder/'roundtrip.npy'),'timing':timing,'generation_seed':0,'config':spec['config']})
        write_json(out/'progress.json',{'utc':now(),'stage':'inference','completed':i+1,'expected':len(rows)})
        print('inference',i+1,len(rows),flush=True)
    del model;gc.collect();torch.cuda.empty_cache()
    clap,pq,error=metric_models(a.metric_assets)
    if pq is None:raise RuntimeError('Pinned PQ unavailable')
    write_json(out/'capability.json',{'utc':now(),'device':torch.cuda.get_device_name(0),'packages':{name:importlib.metadata.version(name) for name in ['numpy','scipy','librosa','scikit-image','torch','torchaudio','laion-clap','audiobox-aesthetics','transformers','safetensors']},'metric_manifest_sha256':sha(a.metric_assets/'manifest.json')})
    for i,row in enumerate(rows):
        target=load_audio(a.inputs/'audio'/row['id']/'target.flac')[:,:SAMPLES]
        audios={'baseline':np.load(out/'baseline'/row['id']/'audio.npy'),'input':load_audio(a.inputs/'audio'/row['id']/'input.flac')[:,:SAMPLES],'target':target}
        for role,audio in audios.items():
            guard();folder=out/'metrics'/role;folder.mkdir(parents=True,exist_ok=True)
            path=folder/(row['id']+'.json');embed=folder/(row['id']+'.npy')
            if path.exists():
                p=read_json(path);assert p['identity_sha256']==identity and sha(embed)==p['embedding_sha256'];continue
            metrics,intermediate=score(audio,target,row['specifics'])
            with torch.inference_mode():
                emb=clap_embedding(clap,audio);metrics['pq']=pq_score(pq,audio)
            np.save(embed,emb,allow_pickle=False)
            write_json(path,{'utc':now(),'id':row['id'],'source_id':row['source_id'],'role':role,'identity_sha256':identity,'metrics':metrics,'intermediate':intermediate,'embedding_sha256':sha(embed),'waveform_sha256':digest({'shape':list(audio.shape),'pcm_sha256':__import__('hashlib').sha256(audio.tobytes()).hexdigest()}),'config':spec['config'],'generation_seed':0})
        write_json(out/'progress.json',{'utc':now(),'stage':'metrics_v5_and_attributes','completed':i+1,'expected':len(rows)})
        print('metrics',i+1,len(rows),flush=True)
    del clap,pq;gc.collect();torch.cuda.empty_cache()
    import laion_clap
    original=laion_clap.CLAP_Module(enable_fusion=False,amodel='HTSAT-tiny',device='cuda:0')
    checkpoint=a.inputs/'630k-audioset-best.pt'
    assert sha(checkpoint)==spec['original_clap_sha256']
    original.load_ckpt(str(checkpoint),verbose=False);original.eval().requires_grad_(False)
    for i,row in enumerate(rows):
        for role in ['baseline','input','target']:
            guard();folder=out/'original_clap'/role;folder.mkdir(parents=True,exist_ok=True)
            path=folder/(row['id']+'.json');embed=folder/(row['id']+'.npy')
            if path.exists():
                p=read_json(path);assert p['identity_sha256']==identity and sha(embed)==p['embedding_sha256'];continue
            audio=np.load(out/'baseline'/row['id']/'audio.npy') if role=='baseline' else load_audio(a.inputs/'audio'/row['id']/(role+'.flac'))[:,:SAMPLES]
            seed=int(digest([8203,row['id']])[:8],16);np.random.seed(seed);random.seed(seed);torch.manual_seed(seed)
            with torch.inference_mode():emb=original.get_audio_embedding_from_data([mono_48k(audio)],use_tensor=False)[0]
            np.save(embed,emb,allow_pickle=False)
            write_json(path,{'utc':now(),'id':row['id'],'role':role,'identity_sha256':identity,'seed':seed,'embedding_sha256':sha(embed),'checkpoint_sha256':spec['original_clap_sha256']})
        print('original_clap',i+1,len(rows),flush=True)
    write_json(out/'completion.json',{'utc':now(),'status':'completed_pending_verification','n':len(rows),'identity_sha256':identity,'wall_seconds':time.monotonic()-started})

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--metric-assets',type=Path,required=True);p.add_argument('--max-seconds',type=int,required=True);run(p.parse_args())
