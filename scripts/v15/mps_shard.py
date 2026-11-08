"""Authorized, resumable whole-shard MPS inference; no target metrics or network."""
from common import *
import argparse
import resource
import shutil
import sys
import traceback
import importlib.metadata
import numpy as np
import torch
import yaml
from threadpoolctl import threadpool_limits
from mps_positional import install

PARAMETERS = {'steps':10,'solver':'Euler','guidance':1,'seed':0,'seconds':30,
              'transformer_autocast':'float16','vae_text':'float32','positional':'float32 MPS only'}
DEADLINE = dt.datetime(2026,11,9,tzinfo=dt.timezone.utc)


def verify_resume(folder, identity):
    receipt = folder/'receipt.json'
    if receipt.exists():
        value = read(receipt)
        assert value['identity_sha256'] == identity
        for item in value['outputs'].values():
            assert sha(item['path']) == item['sha256'], 'Resume hash mismatch'
        return value
    assert not folder.exists() or not any(folder.iterdir()), 'Interrupted intent: reconcile without replay'
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--shard',type=int,choices=[1,2],required=True)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    suffix = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    name=f'mps-shard-s{args.shard}'
    ctx=launch(name+'-'+suffix,'scripts/v15/mps_shard.py',device='mps',parameters=PARAMETERS)
    guards=[mutex('sonicmaster-inference'),mutex('heavy-cpu-slot-1'),mutex('heavy-cpu-slot-2')]
    limits=threadpool_limits(limits=1)
    torch.set_num_threads(2)
    dest=OUT/name
    if not args.resume:
        dest.mkdir(exist_ok=False)
    else:
        assert dest.exists() and not (dest/'completion.json').exists()
    result={'utc':now(),'status':'running','device':'mps','label':'DEVICE DEVIATION',
            'shard':args.shard,'expected':237,'completed':0,'network':False,'test_scored':False,
            'target_audio_loaded':False,'gpu_t4_hours':0,'parameters':PARAMETERS}
    try:
        approval=read(OUT/'r2-authorization/user-approval.json')
        assert approval['permissions']['mps_float32_positional_embedding'] is True
        amendment=approval['amendment']
        assert sha(amendment['path']) == amendment['sha256']
        assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+amendment['path']])).hexdigest() == amendment['sha256']
        eqpath=OUT/'mps-equivalence8/result.json'
        eq=read(eqpath)
        assert eq['equivalence_pass'] and len(eq['sources_completed']) == 8
        assert all(r['pass'] for r in eq['sources_completed'])
        blocker=OUT/('new-private-s2/verify-result.json' if args.shard==2 else 's1-create-attempt2/verification/result.json')
        assert read(blocker)['status'] == 'blocked'
        assert torch.backends.mps.is_available()
        assert 'AC Power' in subprocess.check_output(['pmset','-g','batt'],text=True)
        estimate=eq['shard_estimate_hours']
        assert estimate<=10 and (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>estimate*3600
        free=shutil.disk_usage('.').free
        memory=int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True))
        assert free>20*1024**3 and memory>2*eq['peak_ram_bytes']
        for lock in ['r1-lock.json','audio-adapter-lock.json','r2-analysis-code-lock.json']:
            assert all(sha(p)==h for p,h in read(V8/lock)['files'].items())
        rows=[json.loads(line) for line in (V8/'r2-manifest.jsonl').read_text().splitlines()]
        assert len(rows)==474 and len({r['source_id'] for r in rows})==474
        rows=rows[(args.shard-1)*237:args.shard*237]
        build=read(V8/f'dataset-s{args.shard}/build.json')
        expected={f'audio/{r["id"]}/input.flac':build['files'][f'audio/{r["id"]}/input.flac'] for r in rows}
        assert all(sha(V8/'inputs'/p)==h for p,h in expected.items())
        spec={'rows':rows,'input_files':expected,'parameters':PARAMETERS,'amendment':amendment,
              'equivalence':artifact(eqpath),'blocker':artifact(blocker),'device':'mps','label':'DEVICE DEVIATION',
              'manifest':artifact(V8/'r2-manifest.jsonl'),'audio_adapter':artifact(V8/'audio-adapter-lock.json')}
        identity=hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest()
        spec['identity_sha256']=identity
        if args.resume:
            assert read(dest/'spec.json')==spec
        else:
            put(dest/'spec.json',spec)
        put(dest/('launch-gate-'+suffix+'.json'),{'utc':now(),'equivalence':artifact(eqpath),
            'blocker':artifact(blocker),'estimate_hours':estimate,'cap_hours':10,'free_disk_bytes':free,
            'physical_memory_bytes':memory,'ac_power':True,'deadline':DEADLINE.isoformat(),
            'process_parent':subprocess.check_output(['ps','-p',str(os.getppid()),'-o','comm='],text=True).strip(),
            'all_input_hashes_verified':True,'heavy_cpu_slots':2,'identity_sha256':identity})
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1')
        os.environ.pop('PYTORCH_ENABLE_MPS_FALLBACK',None)
        from sonic_refine.offline_assets import resolve_offline_assets
        from sonic_v8.audio_io import inspect_audio
        manifest=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json')
        assets=resolve_offline_assets(manifest,OUT/'local-only'/name/'assets')
        sys.path.insert(0,str(Path('vendor/sonicmaster').resolve()))
        from model import TangoFlux
        from safetensors.torch import load_file
        from diffusers import AutoencoderOobleck
        original_rope,patch=install()
        assert patch=={k:v for k,v in eq['positional_patch'].items() if k!='script'}
        assert artifact('scripts/v15/mps_positional.py')==eq['positional_patch']['script']
        config=yaml.safe_load(Path('vendor/sonicmaster/configs/tangoflux_config.yaml').read_text())['model']
        model=TangoFlux(config=config,text_encoder_dir=assets['text'])
        weights=load_file(assets['checkpoint'])
        missing,extra=model.load_state_dict(weights,strict=False)
        assert not extra and all(k.startswith('text_encoder.') for k in missing)
        del weights
        model.to('mps').eval().requires_grad_(False)
        original_encode=model.encode_text
        def text_fp32(prompts):
            with torch.autocast('mps',enabled=False):return original_encode(prompts)
        model.encode_text=text_fp32
        vae=AutoencoderOobleck.from_pretrained(assets['vae'],subfolder='vae',local_files_only=True).to('mps').eval().requires_grad_(False)
        torch.mps.synchronize()
        put(dest/('model-ready-'+suffix+'.json'),{'utc':now(),'setup_seconds':time.monotonic()-ctx['start'],
            'asset_manifest':artifact(manifest),'patch':eq['positional_patch'],
            'versions':{n:importlib.metadata.version(n) for n in ['torch','diffusers','transformers','numpy','librosa']}})
        receipts=[]
        for i,row in enumerate(rows):
            stop()
            assert dt.datetime.now(dt.timezone.utc)<DEADLINE and time.monotonic()-ctx['start']<10*3600
            assert 'AC Power' in subprocess.check_output(['pmset','-g','batt'],text=True)
            folder=dest/'baseline'/row['id']
            previous=verify_resume(folder,identity)
            if previous is None:
                folder.mkdir(parents=True,exist_ok=True)
                inp_path=V8/'inputs/audio'/row['id']/'input.flac'
                audio,adapter=inspect_audio(inp_path)
                put(folder/'intent.json',{'utc':now(),'id':row['id'],'source_id':row['source_id'],
                    'identity_sha256':identity,'input':artifact(inp_path),'adapter':adapter,'no_automatic_replay':True})
                started=time.monotonic()
                with torch.inference_mode():
                    latent=vae.encode(torch.from_numpy(audio).to('mps').unsqueeze(0)).latent_dist.mode().transpose(1,2)
                    assert latent.shape==(1,645,64)
                    with torch.autocast('mps',dtype=torch.float16):
                        pred=model.inference_flow(latent,row['prompt'],audiocond_latents=None,
                            num_inference_steps=10,guidance_scale=1,duration=30,seed=0,disable_progress=True,solver='Euler')
                    wave=vae.decode(pred.float().transpose(1,2)).sample[0].clamp(-1,1).float().cpu().numpy()
                    roundtrip=vae.decode(latent.float().transpose(1,2)).sample[0].clamp(-1,1).float().cpu().numpy()
                    encoded,mask=model.encode_text([row['prompt']])
                    embedding=((encoded*mask.unsqueeze(-1)).sum(1)/mask.sum(1,keepdim=True))[0].float().cpu().numpy()
                torch.mps.synchronize()
                assert wave.shape==roundtrip.shape==(2,1320960)
                assert all(np.isfinite(a).all() for a in [wave,roundtrip,embedding])
                outputs={}
                media=OUT/'local-only'/name/row['id'];media.mkdir(parents=True,exist_ok=True)
                for key,value in [('audio',wave),('roundtrip',roundtrip),('prompt_embedding',embedding)]:
                    path=media/(key+'.npy')
                    with path.open('xb') as stream:np.save(stream,value,allow_pickle=False)
                    outputs[key]=artifact(path)
                put(folder/'receipt.json',{'utc':now(),'id':row['id'],'source_id':row['source_id'],
                    'identity_sha256':identity,'device':'mps','label':'DEVICE DEVIATION','outputs':outputs,
                    'seconds':time.monotonic()-started,'generation_seed':0,'parameters':PARAMETERS,'adapter':adapter,
                    'test_scored':False,'target_audio_loaded':False})
            receipts.append(artifact(folder/'receipt.json'))
            result['completed']=i+1
            print(json.dumps({'utc':now(),'shard':args.shard,'completed':i+1,'expected':237,'id':row['id']}),flush=True)
        result.update(status='inference_complete_pending_metrics',receipts=receipts,identity_sha256=identity)
        put(dest/'completion.json',dict(result,utc_finished=now(),wall_s=time.monotonic()-ctx['start']))
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,reason=redact(str(error)),traceback=redact(traceback.format_exc()))
    finally:
        result.update(utc_finished=now(),wall_s=time.monotonic()-ctx['start'],cpu_s=time.process_time()-ctx['cpu_start'],
            peak_ram_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        rp=dest/('result-'+suffix+'.json');put(rp,result)
        record(ctx,name+'-'+suffix,[rp],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ['receipts','traceback']}),flush=True)


if __name__=='__main__':main()
