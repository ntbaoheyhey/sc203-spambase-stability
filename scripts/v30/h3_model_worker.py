"""Native H3 model execution. This module is never imported on the Mac."""
from datetime import datetime,timezone
import hashlib
import importlib.util
import inspect
import json
import os
from pathlib import Path
import random
import sys
import time


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def write(path,value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main(spec):
    assert Path('/kaggle/input').is_dir()
    import numpy as np
    import soundfile as sf
    import torch
    from scipy.signal import resample_poly
    assert torch.cuda.is_available() and torch.cuda.device_count()==1
    properties=torch.cuda.get_device_properties(0);assert 'T4' in properties.name
    torch.set_num_threads(2);torch.set_float32_matmul_precision('highest')
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    out=Path(spec['output_root']);records=[];error=None;load_s=None;model=None
    hardware=dict(gpu=properties.name,total_memory_bytes=properties.total_memory,
        torch=torch.__version__,cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
        python=sys.version,numpy=np.__version__,scipy=__import__('scipy').__version__,
        visible_gpu=os.environ['CUDA_VISIBLE_DEVICES'],cpu_threads=2,tf32=False,dtype='float32')
    hardware['free_memory_bytes_before_load'] = torch.cuda.mem_get_info()[0]

    def seed():
        random.seed(42);np.random.seed(42);torch.manual_seed(42);torch.cuda.manual_seed_all(42)
        torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False

    def save_wave(path,wave):
        assert wave.ndim==1 and len(wave)==1234800 and np.isfinite(wave).all()
        sf.write(path,np.stack([wave,wave],axis=1).astype(np.float32),44100,subtype='FLOAT')
        return dict(file=str(path.relative_to(out)),sha256=sha(path),frames=1234800,
            sample_rate=44100,channels=2,mono_duplicated=True)

    def function(module,name,needle,replacement,strict,extra=None):
        original=inspect.getsource(getattr(module,name));assert original.count(needle)==1
        source=original.replace(needle,replacement) if strict else original
        namespace=dict(module.__dict__);namespace.update(extra or {})
        exec(compile(source,'<h3-native-policy>','exec'),namespace)
        return namespace[name],dict(original_source_sha256=hashlib.sha256(original.encode()).hexdigest(),
            execution_source_sha256=hashlib.sha256(source.encode()).hexdigest(),strict_coverage=strict)

    try:
        seed();torch.cuda.reset_peak_memory_stats();begin=time.perf_counter()
        if spec['model']=='audiosr':
            import audiosr.pipeline as module
            original=module.download_checkpoint
            original_load=module.LatentDiffusion.load_state_dict;state_keys=[]
            def checked_load(instance,state,strict=True):
                result=original_load(instance,state,strict=strict)
                state_keys.append(dict(missing=list(result.missing_keys),unexpected=list(result.unexpected_keys)))
                assert not result.missing_keys and not result.unexpected_keys
                return result
            module.LatentDiffusion.load_state_dict=checked_load
            module.download_checkpoint=lambda name:str(spec['checkpoint_path']) if name=='basic' else (_ for _ in ()).throw(AssertionError(name))
            try:model=module.build_model(device=torch.device('cuda:0'),model_name='basic')
            finally:
                module.download_checkpoint=original
                module.LatentDiffusion.load_state_dict=original_load
            assert len(state_keys)==1
            hardware['state_keys']=state_keys
        elif spec['model']=='resemble':
            import resemble_enhance.inference as module
            from resemble_enhance.enhancer.inference import load_enhancer
            model=load_enhancer(Path(spec['checkpoint_path']).parents[3],torch.device('cuda:0'))
            model.configurate_(nfe=32,solver='midpoint',lambd=0.5,tau=0.5)
            # Remove weight normalization once before paired timing, as native inference does.
            module.remove_weight_norm_recursively(model)
        else:
            assert spec['model']=='apollo'
            path=Path(spec['source_root'])/'inference.py'
            module_spec=importlib.util.spec_from_file_location('h3_apollo_native',path)
            module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
            model=module.look2hear.models.BaseModel.from_pretrain(spec['checkpoint_path'],
                sr=44100,win=20,feature_dim=256,layer=6).cuda().eval()
        torch.cuda.synchronize();load_s=time.perf_counter()-begin
        assert {p.dtype for p in model.parameters()}=={torch.float32}
        assert {str(p.device) for p in model.parameters()}=={'cuda:0'}
        hardware.update(load_peak_allocated_bytes=torch.cuda.max_memory_allocated(),
            load_peak_reserved_bytes=torch.cuda.max_memory_reserved())
        for item in spec['rows']:
            folder=out/'audio'/item['source_id'];folder.mkdir(parents=True,exist_ok=False)
            signals={};pins={}
            for arm in ['C','X']:
                path=Path(spec['stage_root'])/item[arm+'_file'];assert sha(path)==item[arm+'_sha256']
                wave,sr=sf.read(path,always_2d=True,dtype='float32')
                assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                signals[arm]=wave[:1234800].mean(axis=1)
                pins[arm]=save_wave(folder/(arm+'.wav'),signals[arm])
            native_input=folder/'native-X.wav'
            sf.write(native_input,signals['X'],44100,subtype='FLOAT')
            order=['S_off','S_on'] if item['cohort_index']%2==0 else ['S_on','S_off']
            if spec['model']=='apollo':order=['S_off']
            arms={};plans={}
            for arm in order:
                strict=arm=='S_on';seed();calls=[];hook=None
                torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize()
                start=time.perf_counter()
                if spec['model']=='audiosr':
                    native=model.generate_batch
                    def counted(batch,*args,**kwargs):
                        calls.append(dict(duration=kwargs['duration'],input_shape=list(batch['waveform'].shape)))
                        return native(batch,*args,**kwargs)
                    model.generate_batch=counted
                    fn,policy=function(module,'super_resolution_long_audio',
                        'for start_sample in range(0, total_samples, step_samples):',
                        'starts = [0]\n    while starts[-1] + chunk_samples < total_samples:\n        starts.append(starts[-1] + step_samples)\n    for start_sample in starts:',strict)
                    try:wave=fn(model,str(native_input),seed=42,ddim_steps=50,guidance_scale=3.5,
                        chunk_duration_s=15,overlap_duration_s=2)
                    finally:model.generate_batch=native
                    assert tuple(wave.shape)==(1,1344000)
                    output=resample_poly(wave[0].detach().cpu().numpy(),147,160).astype(np.float32)
                    plans[arm]=[0,624000] if strict else [0,624000,1248000]
                elif spec['model']=='resemble':
                    native=module.inference_chunk
                    def counted(model,chunk,sr,device,*args,**kwargs):
                        calls.append(dict(input_frames=len(chunk),sample_rate=sr))
                        return native(model,chunk,sr,device,*args,**kwargs)
                    fn,policy=function(module,'inference',
                        'for start in trange(0, dwav.shape[-1], hop_length):',
                        'starts = [0]\n    while starts[-1] + chunk_length < dwav.shape[-1]:\n        starts.append(starts[-1] + hop_length)\n    for chunk_index in trange(len(starts)):\n        start = starts[chunk_index]',strict,
                        dict(inference_chunk=counted))
                    wave,sr=fn(model,torch.from_numpy(signals['X']),44100,torch.device('cuda:0'),
                        chunk_seconds=15.0,overlap_seconds=2.0)
                    assert sr==44100 and tuple(wave.shape)==(1234800,)
                    output=wave.detach().cpu().numpy().astype(np.float32)
                    plans[arm]=[0,573300] if strict else [0,573300,1146600]
                else:
                    plans[arm]=module.chunk_starts(1234800,661500,88200);assert plans[arm]==[0,573300]
                    hook=model.register_forward_hook(lambda mod,args,result:calls.append(dict(input_shape=list(args[0].shape))))
                    try:
                        with torch.inference_mode():wave=module.run_model(model,
                            torch.from_numpy(signals['X'][None,None,:]),torch.device('cuda:0'),
                            chunk_samples=661500,overlap_samples=88200,chunk_batch_size=1,chunk_pad_samples=0)
                    finally:hook.remove()
                    assert tuple(wave.shape)==(1,1,1234800)
                    output=wave[0,0].detach().cpu().numpy().astype(np.float32)
                    policy=dict(strict_coverage=True,native_already_coverage_aware=True)
                torch.cuda.synchronize();inference_s=time.perf_counter()-start
                assert len(calls)==(2 if strict or spec['model']=='apollo' else 3),calls
                begin_export=time.perf_counter();pin=save_wave(folder/(arm+'.wav'),output)
                export_s=time.perf_counter()-begin_export
                allocated=torch.cuda.max_memory_allocated();reserved=torch.cuda.max_memory_reserved()
                assert allocated<=properties.total_memory and reserved<=properties.total_memory
                arms[arm]=dict(pin,record=dict(starts=plans[arm],calls=calls,model_calls=len(calls),
                    inference_s=inference_s,export_s=export_s,pipeline_s_including_export=inference_s+export_s,
                    peak_allocated_bytes=allocated,peak_reserved_bytes=reserved,policy=policy,seed=42,
                    cudnn_deterministic=torch.backends.cudnn.deterministic,cudnn_benchmark=torch.backends.cudnn.benchmark,
                    output_frames=1234800,actual_device_fit=True))
            if spec['model']=='apollo':
                arms['S_on']=dict(arms['S_off'],alias_of='S_off');plans['S_on']=plans['S_off']
            row=dict(source_id=item['source_id'],item_id=item['id'],group=item['group'],vocal_class=item['vocal_class'],
                cohort_index=item['cohort_index'],input_hashes={a:item[a+'_sha256'] for a in ['C','X']},
                reference_pins=pins,arms=arms,execution_order=order,plans=plans,input_seconds=28)
            write(out/(item['source_id']+'.json'),row);records.append(row)
            print('H3_SOURCE_COMPLETE',spec['model'],item['source_id'],flush=True)
    except Exception as exc:
        error=dict(type=type(exc).__name__,detail=str(exc)[:2000])
    finally:
        write(out/f'worker{spec["rank"]}-result.json',dict(status='ERROR' if error else 'COMPLETE',
            rows=records,error=error,hardware=hardware,model_load_s=load_s,model=spec['model'],
            utc=datetime.now(timezone.utc).isoformat()))
    if error:raise RuntimeError('H3 model worker failed; see retained result')


if __name__=='__main__':main(json.loads(Path(sys.argv[1]).read_text()))
