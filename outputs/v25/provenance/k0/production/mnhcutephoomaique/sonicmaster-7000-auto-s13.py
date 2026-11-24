# RUN literal omitted; original SHA256 d3ca44dc87e7287bde03c0bf90a1a48fc3073a2a510716af7f88871de7c9a275; config in sources.json.
"""Bounded runtime/equivalence benchmark; RUN embedded by builder. No training/scoring."""
import os,sys,time,signal,subprocess,json,hashlib,io,statistics,gc,zipfile,stat
from pathlib import Path
os.environ.setdefault('RUN7000_STARTED',str(time.time()))
os.environ['USE_TF']='0';os.environ['USE_FLAX']='0'
START=float(os.environ['RUN7000_STARTED'])
def deadline(signum,frame):raise TimeoutError('run7000 benchmark script time cap')
signal.signal(signal.SIGALRM,deadline)
signal.alarm(max(1,int(RUN['cap_seconds']-(time.time()-START))))
OUT=Path('/kaggle/working/run7000_production');OUT.mkdir(exist_ok=True)
def save(name,obj):
    p=OUT/name;t=p.with_suffix('.part');t.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');os.replace(t,p)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(1024*1024):h.update(b)
    return h.hexdigest()
save('status.json',{'status':'initializing','samples_expected':len(RUN['cases'])})
if os.environ.get('RUN7000_ENV_READY')!='1':
    subprocess.run([sys.executable,'-m','pip','uninstall','-y','torchvision','peft','torchao'],check=True)
    subprocess.run([sys.executable,'-m','pip','install','-q','numpy==2.1.3','scipy==1.16.3','soundfile==0.14.0','diffusers==0.35.1','transformers==4.57.1','accelerate==1.11.0','torchlibrosa==0.1.0','sentencepiece','datasets','safetensors','huggingface_hub==0.36.0','librosa==0.11.0','scikit-image==0.25.2'],check=True)
    os.environ['RUN7000_ENV_READY']='1';os.execv(sys.executable,[sys.executable]+sys.argv)
import torch,numpy as np,soundfile as sf,yaml,importlib.metadata
from huggingface_hub import hf_hub_download,snapshot_download
from safetensors.torch import load_file
from diffusers import AutoencoderOobleck
expected=RUN['config']['run_lock']
assert torch.cuda.is_available() and torch.__version__==expected['torch'],(torch.__version__,expected['torch'])
assert torch.cuda.get_device_name(0)==expected['gpu']
for name,version in expected['packages'].items():assert importlib.metadata.version(name)==version,(name,importlib.metadata.version(name))
stage_candidates=list(Path('/kaggle/input').rglob('stage_manifest.json'));assert len(stage_candidates)==1
stage=stage_candidates[0].parent
assert sha(stage/'stage_manifest.json')==RUN['stage_manifest_sha256']
stage_manifest=json.loads((stage/'stage_manifest.json').read_text(encoding='utf-8'))
assert stage_manifest['shard']==RUN['shard'] and stage_manifest['dataset_revision']==RUN['config']['dataset']['revision']
cases=json.loads((stage/'cases.json').read_text(encoding='utf-8'));assert cases==RUN['cases']
assert stage_manifest['cases_sha256']==RUN['case_sha256']
for a in stage_manifest['assets']:
    p=stage/a['file'];assert sha(p)==a['sha256'] and p.stat().st_size==a['bytes']
    info=sf.info(p);assert info.samplerate==44100 and info.channels==2 and info.frames==1323000 and info.subtype=='PCM_16'
assert {a['sample_id'] for a in stage_manifest['assets'] if a['branch']=='input'}=={c['sample_id'] for c in cases}
save('input_provenance.json',stage_manifest)
save('cases.json',cases)
vaes=list(Path('/kaggle/input').rglob('diffusion_pytorch_model.safetensors'));assert len(vaes)==1
vd=vaes[0].parent;prov=json.loads((vd/'provenance.json').read_text());assert prov['revision']==expected['vae_revision']
for a in prov['assets']:assert sha(vd/a['file'])==a['sha256']
repo=Path('/tmp/SonicMaster')
subprocess.run(['git','clone','-q','https://github.com/AMAAI-Lab/SonicMaster.git',str(repo)],check=True)
subprocess.run(['git','-C',str(repo),'checkout','-q',expected['code_commit']],check=True)
assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()==expected['code_commit']
sys.path.insert(0,str(repo));from model import TangoFlux
td=snapshot_download('google/flan-t5-large',revision=expected['text_revision'],allow_patterns=['*.json','*.model','*.safetensors','pytorch_model.bin'])
cfg=yaml.safe_load((repo/'configs/tangoflux_config.yaml').read_text())
model=TangoFlux(cfg['model'],text_encoder_dir=td)
weights=Path(hf_hub_download(RUN['config']['model']['repo'],RUN['config']['model']['weights_file'],revision=RUN['config']['model']['revision']))
assert sha(weights)==expected['weights_sha256']
weights_state=load_file(str(weights));res=model.load_state_dict(weights_state,strict=False)
assert set(res.missing_keys)<={'text_encoder.encoder.embed_tokens.weight'} and not res.unexpected_keys
assert model.text_encoder.shared.weight.data_ptr()==model.text_encoder.encoder.embed_tokens.weight.data_ptr()
del weights_state
model=model.to('cuda').eval();vae=AutoencoderOobleck.from_pretrained(str(vd),local_files_only=True).to('cuda').eval()
torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
assert next(model.parameters()).dtype==torch.float32 and next(vae.parameters()).dtype==torch.float32
save('run_lock.json',expected)
save('environment.json',{'torch':torch.__version__,'gpu':torch.cuda.get_device_name(0),'python':sys.version,'packages':{n:importlib.metadata.version(n) for n in ['numpy','scipy','soundfile','diffusers','transformers','librosa','scikit-image','huggingface_hub']},'tf32':True,'model_py_sha256':sha(repo/'model.py')})
ready=time.time()-START;save('timings.json',{'setup_seconds':ready})
save('status.json',{'status':'benchmark_running','samples':len(cases)})
"""Production tail appended to the locked benchmark's environment/model setup."""
audio=OUT/'audio';audio.mkdir(exist_ok=True)
receipts=[]
save('production_lock.json',{'plan_sha256':RUN['plan_sha256'],'shard':RUN['shard'],
    'manifest_sha256':RUN['manifest_sha256'],'config':RUN['config'],
    'optimization':'baseline_no_grad','expected_sample_ids':[c['sample_id'] for c in cases]})
for case in cases:
    if time.time()-START>RUN['cap_seconds']-120:
        save('status.json',{'status':'incomplete_time_cap','completed':len(receipts),'expected':len(cases)})
        raise TimeoutError('Not enough script budget for another sample')
    sid=case['sample_id'];torch.cuda.synchronize();begin=time.perf_counter()
    y,sr=sf.read(stage/'audio'/f'{sid}_input.wav')
    assert sr==44100 and y.shape==(1323000,2) and np.isfinite(y).all()
    x=torch.tensor(y.T,dtype=torch.float32,device='cuda').unsqueeze(0)
    with torch.no_grad():
        z=vae.encode(x).latent_dist.mode()
        v=vae.decode(z).sample.cpu().squeeze(0).numpy().T
        zout=model.inference_flow(z.transpose(1,2),case['prompt'],audiocond_latents=None,
            num_inference_steps=10,timesteps=None,guidance_scale=1.0,duration=30,seed=0,
            disable_progress=True,num_samples_per_prompt=1,callback_on_step_end=None,solver='Euler')
        s=vae.decode(zout.transpose(2,1)).sample.cpu().squeeze(0).numpy().T
    torch.cuda.synchronize();inference_seconds=time.perf_counter()-begin
    item={'sample_id':sid,'source_id':case['source_id'],'inference_seconds':inference_seconds,'files':{}}
    for branch,values in [('vae',v),('sonicmaster',s)]:
        assert values.shape==(RUN['expected_output_frames'],2) and np.isfinite(values).all()
        path=audio/f'{sid}_{branch}.wav';assert not path.exists()
        part=path.with_suffix('.part')
        sf.write(part,np.clip(values,-1,1),44100,format='WAV',subtype='PCM_16')
        os.replace(part,path)
        info=sf.info(path)
        assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
        item['files'][branch]={'file':'audio/'+path.name,'sha256':sha(path),'bytes':path.stat().st_size,
            'frames':info.frames,'sample_rate':info.samplerate,'channels':info.channels,'subtype':info.subtype}
    receipts.append(item)
    save('receipts.json',receipts)
    save('status.json',{'status':'running','completed':len(receipts),'expected':len(cases),'shard':RUN['shard']})
    print('DONE',sid,len(receipts),'/',len(cases),round(inference_seconds,3),flush=True)
    del x,z,v,zout,s
save('summary.json',{'samples':len(receipts),'script_seconds':time.time()-START,'setup_seconds':ready,
    'mean_inference_seconds':statistics.mean(r['inference_seconds'] for r in receipts),
    'optimization':'baseline_no_grad','training':False})
save('status.json',{'status':'complete','samples':len(receipts),'output_wavs':2*len(receipts),'shard':RUN['shard']})
signal.alarm(0)
