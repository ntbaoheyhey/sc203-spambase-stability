"""CPU-only metric audit using pinned checkpoints and original model definitions.

No Kaggle, downloads, tokenizer, test scoring, selection or altered metric recipe.
Independent tensor preparation/aggregation; neural-network operators are shared.
"""
from independent_waveform import *
import ast, gc, re, types, typing, warnings, zipfile, argparse
import torch
import torch.nn.functional as F

ASSETS=P('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets')
WHEELS=ASSETS/'wheelhouse'

def wheel(name):
    path=next(WHEELS.glob(name+'-*.whl'))
    expected=read(ASSETS/'manifest.json')['files'][str(path.relative_to(ASSETS))]['sha256']
    assert sha(path)==expected
    return path

def definitions(source,names,namespace,filename):
    tree=ast.parse(source)
    nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),filename,'exec'),namespace)

def load_pq(checkpoint):
    sys.path.insert(0,str(wheel('audiobox_aesthetics')))
    from audiobox_aesthetics.model.aes import AesMultiOutput, Normalize
    ckpt=torch.load(checkpoint,map_location='cpu',weights_only=False)
    keys=['proj_num_layer','proj_ln','proj_act_fn','proj_dropout','nth_layer','use_weighted_layer_sum','precision','normalize_embed','output_dim']
    model=AesMultiOutput(**{k:ckpt['model_cfg'][k] for k in keys},target_transform=ckpt['target_transform'])
    state={re.sub('^model.','',k):v for k,v in ckpt['state_dict'].items()}
    model.load_state_dict(state,strict=True);model=model.to('cpu').eval().requires_grad_(False)
    model.precision=torch.float32;model.enable_autocast=False
    normalization=Normalize(**{k:ckpt['target_transform']['PQ'][k] for k in ['mean','std']})
    with zipfile.ZipFile(wheel('torchaudio')) as z:
        source=z.read('torchaudio/functional/functional.py').decode()
    ns={'torch':torch,'math':math,'warnings':warnings,'Optional':typing.Optional,'Tensor':torch.Tensor,'F':F,'_CPU':torch.device('cpu')}
    definitions(source,['_get_sinc_resample_kernel','_apply_sinc_resample_kernel','resample'],ns,'pinned_torchaudio_resample')
    del state,ckpt;gc.collect()
    def score(mono):
        audio=ns['resample'](torch.from_numpy(mono).reshape(1,-1),48000,16000)
        segments=[];masks=[];weights=[]
        for start in range(0,audio.shape[-1],160000):
            clip=audio[:,start:start+160000];length=clip.shape[-1]
            clip=F.pad(clip,(0,160000-length));mask=torch.zeros_like(clip,dtype=torch.bool);mask[:,:length]=True
            segments.append(clip);masks.append(mask);weights.append(length/160000)
        weights=torch.tensor(weights)
        with torch.inference_mode():
            values=normalization.inverse(model({'wav':torch.stack(segments),'mask':torch.stack(masks)})['PQ'])
        return float((values*weights).sum()/weights.sum())
    return score,{'all_parameters_cpu':all(p.device.type=='cpu' for p in model.parameters()),'loaded_parameter_elements':sum(p.numel() for p in model.parameters()),'strict_state_dict':True,'loader':'AesMultiOutput from pinned wheel; explicit CPU construction and independent segmentation/weighted aggregation; pinned torchaudio resampler functions unchanged'}

def load_clap(checkpoint):
    sys.path.insert(0,str(wheel('torchlibrosa')))
    pkg=types.ModuleType('audit_clap');pkg.__path__=[];sys.modules['audit_clap']=pkg
    with zipfile.ZipFile(wheel('laion_clap')) as z:
        utils=types.ModuleType('audit_clap.utils');utils.__dict__.update(torch=torch,np=np)
        definitions(z.read('laion_clap/clap_module/utils.py').decode(),['do_mixup','interpolate'],utils.__dict__,'pinned_clap_audio_utilities')
        sys.modules[utils.__name__]=utils
        for name in ['feature_fusion','htsat']:
            module=types.ModuleType('audit_clap.'+name);module.__package__='audit_clap';sys.modules[module.__name__]=module
            exec(compile(z.read('laion_clap/clap_module/'+name+'.py'), 'pinned_clap_'+name, 'exec'),module.__dict__)
        cfg=json.loads(z.read('laion_clap/clap_module/model_configs/HTSAT-base.json'))
        model_source=z.read('laion_clap/clap_module/model.py').decode()
        # Assert pinned upstream projection activation/default, before using it.
        assert 'mlp_act: str = "relu"' in model_source or "mlp_act: str = 'relu'" in model_source
    branch=module.create_htsat_model(types.SimpleNamespace(**cfg['audio_cfg']),enable_fusion=False)
    state=torch.load(checkpoint,map_location='cpu',weights_only=False)
    if 'state_dict' in state:state=state['state_dict']
    state={k.removeprefix('module.'):v for k,v in state.items()}
    branch_state={k.removeprefix('audio_branch.'):v for k,v in state.items() if k.startswith('audio_branch.')}
    proj_state={k.removeprefix('audio_projection.'):v for k,v in state.items() if k.startswith('audio_projection.')}
    assert set(proj_state)=={'0.weight','0.bias','2.weight','2.bias'}
    projection=torch.nn.Sequential(torch.nn.Linear(proj_state['0.weight'].shape[1],proj_state['0.weight'].shape[0]),torch.nn.ReLU(),torch.nn.Linear(proj_state['2.weight'].shape[1],proj_state['2.weight'].shape[0]))
    branch.load_state_dict(branch_state,strict=True);projection.load_state_dict(proj_state,strict=True)
    branch.eval().requires_grad_(False);projection.eval().requires_grad_(False)
    coverage={'audio_branch_tensors':len(branch_state),'audio_projection_tensors':len(proj_state),'unused_text_and_training_tensors':len(state)-len(branch_state)-len(proj_state),'strict_audio_state_dict':True,'all_parameters_cpu':all(p.device.type=='cpu' for model in [branch,projection] for p in model.parameters()),'loader':'Exact pinned HTSAT-base and projection; audio-only path, unchanged weights; tokenizer and text tower not loaded'}
    del state,branch_state,proj_state;gc.collect()
    def score(mono):
        crops=np.zeros((3,480000),dtype=np.float32)
        for i in range(3):
            a=mono[i*480000:(i+1)*480000];crops[i,:len(a)]=a
        quantized=((np.clip(crops,-1,1)*32767).astype(np.int16)/32767.).astype(np.float32)
        with torch.inference_mode():
            embeddings=F.normalize(projection(branch({'waveform':torch.from_numpy(quantized)},device='cpu')['embedding']),dim=-1).numpy().astype(np.float64)
        return (embeddings/np.linalg.norm(embeddings,axis=1,keepdims=True)).mean(0)
    return score,coverage

def main(mode,attempt):
    suffix='' if attempt==1 else '_repair'+str(attempt-1)
    dest=CONT if attempt==1 else CONT/('learned-'+mode+'-repair'+str(attempt-1))
    ctx=begin('learned_'+mode+suffix,'scripts/v12/independent_learned.py',3600);mutex=guard();torch.set_num_threads(2)
    assert read(CONT/'waveform-audit.json')['status']=='PASS'
    completed=read(CONT/'metric-download-complete.json')
    item=next(r for r in completed['models'] if ('audiobox' if mode=='pq' else 'clap') in r['repo'])
    checkpoint=P(item['data']['path']);assert sha(checkpoint)==item['expected_sha256']
    plan={'utc':now(),'mode':mode,'selection':artifact(CONT/'waveform-audit-plan.json'),'checkpoint':artifact(checkpoint),'device':'cpu','tolerance':1e-4,'tolerance_source':artifact('src/sonic_v8/cpu_replay.py'),'code_dependencies':[artifact('scripts/v12/independent_waveform.py'),artifact('scripts/v12/continuation_common.py')],'wheels':[artifact(wheel(n)) for n in (['audiobox_aesthetics','torchaudio'] if mode=='pq' else ['laion_clap','torchlibrosa'])],'no_network':True,'no_selection':True,'heldout':False,'shared_parts':'Pinned model architecture, weights and neural-network library. Independent input pipeline, model loading and output aggregation.'}
    put(dest/('learned-'+mode+'-plan.json'),plan)
    score,coverage=(load_pq if mode=='pq' else load_clap)(checkpoint)
    put(dest/('learned-'+mode+'-model-coverage.json'),coverage);checks=[]
    for row in selection():
        stop();inp,base,target=waves(row);jobs=[(str(a),*candidate(inp,base,a,row)) for a in ALPHAS]
        jobs.append(('target',target,B1/'metrics/target'/(row['id']+'.json')))
        for role,wave,receipt in jobs:
            stop();started=time.monotonic()
            mono=librosa.resample(wave.astype(np.float32).mean(0),orig_sr=44100,target_sr=48000,res_type='soxr_hq')
            actual=score(mono)
            if mode=='pq':expected=read(receipt)['metrics']['pq'];expected_artifact=artifact(receipt)
            else:
                embedding=receipt.with_suffix('.npy');assert sha(embedding)==read(receipt)['embedding_sha256'];expected=np.load(embedding,allow_pickle=False);expected_artifact=artifact(embedding)
            error=float(np.max(np.abs(np.asarray(actual)-expected)))
            result={'utc':now(),'source_id':row['source_id'],'role':role,'metric':mode,'actual':float(actual) if mode=='pq' else actual.tolist(),'expected':expected_artifact,'abs_error':error,'tolerance':1e-4,'pass':bool(np.isfinite(error) and error<=1e-4),'wall_s':time.monotonic()-started}
            put(dest/('learned-'+mode+'-'+row['id']+'-'+role+'.json'),result);checks.append(result)
            print(mode,row['id'],role,'error',error,'seconds',round(result['wall_s'],2),flush=True)
            if not result['pass']:
                put(dest/('learned-'+mode+'-blocker.json'),{'utc':now(),'result':result,'action':'stop metric branch; preserve originals; no tolerance changes'})
                raise RuntimeError('learned metric mismatch')
    report={'utc':now(),'status':'PASS','mode':mode,'waveforms':len(checks),'source_fraction':4/64,'candidate_fraction':24/384,'max_error':max(r['abs_error'] for r in checks),'tolerance':1e-4,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'coverage':coverage,'checks':checks}
    put(dest/('learned-'+mode+'-audit.json'),report);record(ctx,'continuation_learned_'+mode+suffix,plan,[dest/('learned-'+mode+'-audit.json'),dest/('learned-'+mode+'-plan.json'),dest/('learned-'+mode+'-model-coverage.json')],parent='v12_pilot_inputs')
    print('DONE',mode,'PASS',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['pq','clap']);parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args();logged('learned_'+args.mode+('' if args.attempt==1 else '_repair'+str(args.attempt-1)))
    try:main(args.mode,args.attempt)
    except Exception:traceback.print_exc();raise SystemExit(1)
