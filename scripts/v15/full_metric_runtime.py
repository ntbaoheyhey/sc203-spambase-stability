"""CPU metric runtime reusing frozen definitions; never starts work on import."""
import sys
import importlib.util
from pathlib import Path
sys.path.insert(0,str(Path('scripts/v12').resolve()))
import independent_learned as old
import independent_waveform as wave_independent
spec=importlib.util.spec_from_file_location('full_v15_common','scripts/v15/common.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
import ast
import gc
import json
import types
import zipfile
import functools
import contextlib
import random
import numpy as np
import torch
import librosa
import torch.nn.functional as F
from sonic_v8.audio_io import inspect_audio
from sonic_v8.metrics import score
from sonic_v8 import independent as scalar_independent
from sonic_refine.common import digest
from r2_roster import load_roster


def committed(path):
    assert c.hashlib.sha256(c.subprocess.check_output(['git','show','HEAD:'+str(path)])).hexdigest()==c.sha(path)
    return c.artifact(path)


def authorization():
    p=c.OUT/'r2-authorization/baseline474-user-approval.json';a=c.read(p)
    assert a['fixed_baseline_R2_474_allowed'] is True
    assert a['use_test83_for_selection_or_tuning'] is False
    assert c.sha(a['amendment']['path'])==a['amendment']['sha256']
    committed(a['amendment']['path'])
    committed(c.DOCS/'PREREG_v15_R2_ALT_METRICS.md')
    return c.artifact(p)


def verified_shards():
    mapping={}; evidence=[]
    for shard in (1,2):
        folder=c.OUT/f'mps-shard-s{shard}'
        result=c.read(folder/'completion.json')
        assert result['status']=='inference_complete_pending_metrics' and result['completed']==237
        evidence.append(c.artifact(folder/'completion.json'))
        for pin in result['receipts']:
            assert c.sha(pin['path'])==pin['sha256']
            r=c.read(pin['path']);assert r['identity_sha256']==result['identity_sha256']
            for output in r['outputs'].values():assert c.sha(output['path'])==output['sha256']
            assert r['id'] not in mapping
            mapping[r['id']]=r
    assert len(mapping)==474
    assert set(mapping)=={r['id'] for r in load_roster('fixed_baseline474',True)}
    return mapping,evidence


@functools.lru_cache(maxsize=1)
def input_hashes():
    return {k:v for index in (1,2) for k,v in c.read(c.V8/f'inputs/verification-s{index}.json')['files'].items()}


def waves(row, mapping):
    original=mapping[row['id']]
    root=c.V8/'inputs/audio'/row['id']
    hashes=input_hashes()
    for role in ['input','target']:
        assert c.sha(root/(role+'.flac'))==hashes[f'audio/{row["id"]}/{role}.flac']
    inp,adapter=inspect_audio(root/'input.flac')
    target,_=inspect_audio(root/'target.flac')
    baseline=np.load(original['outputs']['audio']['path'],allow_pickle=False)
    assert baseline.shape==(2,1320960) and baseline.dtype==np.float32 and np.isfinite(baseline).all()
    return inp[:,:1320960],baseline,target[:,:1320960],adapter


def load_metrics(independent=True):
    pins=c.read(old.CONT/'metric-download-complete.json')['models']
    pqpin=next(p for p in pins if 'audiobox' in p['repo'])
    clpin=next(p for p in pins if 'clap' in p['repo'])
    for pin in [pqpin,clpin]:assert c.sha(pin['data']['path'])==pin['expected_sha256']
    pq,pqa=old.load_pq(Path(pqpin['data']['path']))
    clap,cla=old.load_clap(Path(clpin['data']['path']))
    hf=None
    if independent:
        spec=importlib.util.spec_from_file_location('full_hf_check','scripts/v15/clap_independent_repair1.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        model,extractor,audit=module.load_hf(Path(clpin['data']['path']))
        hf=lambda wave:module.embedding(model,extractor,wave)
    return pq,clap,hf,{'pq':pqa,'clap':cla,'pins':[pqpin,clpin]}


def quantized_features(mono, seed):
    """Verbatim upstream preprocessing, isolated from optional text/download code."""
    with zipfile.ZipFile(old.wheel('laion_clap')) as z:
        source=z.read('laion_clap/training/data.py').decode()
    namespace={'np':np,'torch':torch,'F':F,'suppress':contextlib.suppress}
    old.definitions(source,['int16_to_float32','float32_to_int16','get_audio_features'],namespace,'pinned_original_clap_preprocessing')
    np.random.seed(seed);random.seed(seed);torch.manual_seed(seed)
    audio=torch.from_numpy(namespace['int16_to_float32'](namespace['float32_to_int16'](mono))).float()
    return namespace['get_audio_features']({},audio,480000,'rand_trunc','repeatpad',{},False)


def load_original_clap():
    # load_metrics has initialized the exact pinned HTSAT module, not a modified package.
    module=sys.modules['audit_clap.htsat']
    with zipfile.ZipFile(old.wheel('laion_clap')) as z:
        config=json.loads(z.read('laion_clap/clap_module/model_configs/HTSAT-tiny.json'))
        source=z.read('laion_clap/clap_module/model.py').decode()
        hook_source=z.read('laion_clap/hook.py').decode()
        data_source=z.read('laion_clap/training/data.py').decode()
    branch=module.create_htsat_model(types.SimpleNamespace(**config['audio_cfg']),enable_fusion=False)
    checkpoint=c.V8/'inputs/630k-audioset-best.pt'
    assert c.sha(checkpoint)==c.read(c.V8/'original-clap-pin.json')['sha256']
    state=torch.load(checkpoint,map_location='cpu',weights_only=False)
    if 'state_dict' in state:state=state['state_dict']
    state={k.removeprefix('module.'):v for k,v in state.items()}
    bs={k.removeprefix('audio_branch.'):v for k,v in state.items() if k.startswith('audio_branch.')}
    ps={k.removeprefix('audio_projection.'):v for k,v in state.items() if k.startswith('audio_projection.')}
    assert set(ps)=={'0.weight','0.bias','2.weight','2.bias'}
    projection=torch.nn.Sequential(torch.nn.Linear(ps['0.weight'].shape[1],ps['0.weight'].shape[0]),torch.nn.ReLU(),torch.nn.Linear(ps['2.weight'].shape[1],ps['2.weight'].shape[0]))
    branch.load_state_dict(bs,strict=True);projection.load_state_dict(ps,strict=True)
    branch.eval().requires_grad_(False);projection.eval().requires_grad_(False)
    node=next(n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.FunctionDef) and n.name=='get_audio_embedding')
    namespace={'torch':torch,'F':F}
    exec(compile(ast.Module(body=[node],type_ignores=[]),'pinned_clap_get_audio_embedding','exec'),namespace)
    proxy=types.SimpleNamespace(parameters=branch.parameters,encode_audio=lambda data,device:branch(data,device=device),audio_projection=projection)
    proxy.eval=lambda: None
    proxy.get_audio_embedding=lambda data: namespace['get_audio_embedding'](proxy,data)
    hook_node=next(n for n in ast.walk(ast.parse(hook_source)) if isinstance(n,ast.FunctionDef) and n.name=='get_audio_embedding_from_data')
    hook_ns={'torch':torch,'np':np,'F':F,'suppress':contextlib.suppress}
    old.definitions(data_source,['int16_to_float32','float32_to_int16','get_audio_features'],hook_ns,'upstream_clap_hook_preprocessing')
    exec(compile(ast.Module(body=[hook_node],type_ignores=[]),'upstream_clap_hook','exec'),hook_ns)
    hook_proxy=types.SimpleNamespace(model=proxy,enable_fusion=False,model_cfg=config)
    def scorer(mono, key):
        seed=int(digest([8203,key])[:8],16)
        features=quantized_features(mono,seed)
        with torch.inference_mode():
            value=namespace['get_audio_embedding'](proxy,[features])[0].cpu().numpy()
        assert value.shape==(512,) and np.isfinite(value).all()
        return value,seed
    def upstream_hook(mono,key):
        seed=int(digest([8203,key])[:8],16)
        np.random.seed(seed);random.seed(seed);torch.manual_seed(seed)
        with torch.inference_mode():
            return hook_ns['get_audio_embedding_from_data'](hook_proxy,[mono],use_tensor=False)[0]
    scorer.upstream_hook=upstream_hook
    coverage={'checkpoint':c.artifact(checkpoint),'model':'HTSAT-tiny','device':'cpu','strict_audio_state_dict':True,
              'audio_branch_tensors':len(bs),'audio_projection_tensors':len(ps),
              'preprocessing':'verbatim pinned quantization/get_audio_features; rand_trunc/repeatpad; seed8203/id',
              'embedding':'verbatim pinned get_audio_embedding; same operators/weights, not independent model'}
    del state,bs,ps;gc.collect()
    return scorer,coverage


def metric_check(wave,target,row,metrics):
    other=scalar_independent.paired(wave,target)
    attrs=scalar_independent.attributes(wave,target,row['specifics'])
    differences={key:(0 if value is None and metrics[key] is None else abs(value-metrics[key])) for key,value in other.items()}
    differences.update({'attr_'+k:abs(v-metrics['attributes'][k]) for k,v in attrs.items()})
    return {'differences':differences,'tolerance':1e-7,'pass':max(differences.values())<=1e-7}
