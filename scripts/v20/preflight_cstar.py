"""Read-only v20a freeze/checkpoint preflight; keep both user-stop flags intact."""
import datetime as dt
import fcntl
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess

OUT = Path('outputs/v16_20261108T162135Z')
LOCAL = OUT/'local-only/b1-selected-test'
DEST = OUT/'v20a/canonical-preflight.json'

def read(p): return json.loads(Path(p).read_text())
def digest(v): return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''): h.update(b)
    return h.hexdigest()
checked={}
def pin(p):
    path=p['path']; actual=sha(path)
    if actual!=p['sha256']: raise RuntimeError('HASH_MISMATCH: '+path+' expected '+p['sha256']+' actual '+actual)
    checked[path]=actual

def pins(value):
    if isinstance(value,dict):
        if 'path' in value and 'sha256' in value: pin(value)
        for k,v in value.items():
            if k=='sources' and isinstance(v,dict):
                for p,h in v.items():
                    if isinstance(h,str) and len(h)==64: pin(dict(path=p,sha256=h))
            pins(v)
    elif isinstance(value,list):
        for v in value:pins(v)

def committed(path):
    p=Path(path);raw=p.read_bytes()
    for rev in ('HEAD:',':'):
        if subprocess.check_output(['git','show',rev+str(p)])!=raw: raise RuntimeError('UNCOMMITTED: '+str(p))

result=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='FAIL',metric_calls=0,model_inference_calls=0,new_gpu_hours=0)
try:
    assert Path('STOP').is_file() and (OUT/'watch/STOP_WATCHER').is_file()
    frozen=read('FROZEN_SELECTION_v18.json'); committed('FROZEN_SELECTION_v18.json')
    assert Path('FROZEN_SELECTION_v18.json').read_bytes()==subprocess.check_output(['git','show','29e881eb:FROZEN_SELECTION_v18.json'])
    assert digest(frozen['config'])==frozen['config_sha256']=='d796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe'
    assert frozen['scientific_label']=='EXPLORATORY' and frozen['selected_test_passes']==1
    assert digest(frozen['environment'])=='d6d4ab43d1f422fbc4a93fcd2b2cf2a70dff6be8d0927b82b6a966a8d6d255e0'
    pins(frozen)
    for p in frozen['implementations']:committed(p['path'])
    binding=read(OUT/'b1-selected-test/binding.json');pins(binding)
    runtime=read(OUT/'b1-selected-test/runtime.json');pins(runtime)
    canonical=read(binding['canonical']['path']);pins(canonical)
    env=read(OUT/'local-only/b1-official-validation/execution/binding.json');pins({k:env[k] for k in ('sources','model')})
    assert {k:env[k] for k in ('runtime','packages','model')}==frozen['environment']
    r=env['runtime']
    assert digest(dict(sources=env['sources'],model=env['model'],execution=env['execution']))==r['scorer_sha256']
    assert digest({k:v for k,v in env['sources'].items() if 'transform' in k or 'transfer' in k})==r['transform_sha256']
    assert digest(env['packages'])==r['package_lock_sha256']
    assert env['sources']['scripts/v16/b1_val_memory.py']==r['pcm_export_sha256']
    for name,version in env['packages'].items():
        actual=importlib.metadata.version(name)
        if actual!=version:raise RuntimeError('PACKAGE_MISMATCH: '+name+' '+actual+' expected '+version)
    renderer=read(LOCAL/'renders/binding.json');pins({'sources':renderer['sources']})
    assert len(renderer['manifest'])==1400 and digest(renderer['manifest'])==binding['test_manifest_sha256']
    assert len({r['source_id'] for r in renderer['manifest']})==200
    assert runtime['scorer']==read(LOCAL/'scores/binding.json')
    checkpoint=read(OUT/'v19/user-stop/result.json')
    for key in ('evidence_index','scoring_result','inner_result','stop_flag','watcher_stop_flag'):pin(checkpoint[key])
    index=read(checkpoint['evidence_index']['path'])
    assert len(index['samples'])==972 and len(index['metric_requests'])==2916
    assert len({s['sample_id'] for s in index['samples']})==972
    expected_seals=set()
    for s in index['samples']:
        pin(s['result']);pin(s['seal']);expected_seals.add(s['seal']['path'])
        assert read(s['seal']['path'])==dict(result=s['result'])
        sample=read(s['result']['path'])
        assert sample['sample_id']==s['sample_id'] and sample['freeze']==binding['freeze']
        for p in sample['evidence']:pin(p)
    assert {str(p) for p in (LOCAL/'samples').glob('*-complete.json')}==expected_seals
    assert len(list((LOCAL/'samples').glob('*.json')))==1944
    expected_intents=set()
    for m in index['metric_requests']:
        pins(m);expected_intents.add(m['intent']['path'])
        req=read(m['intent']['path'])['request']
        assert req==read(m['result']['path'])['request']
        assert read(m['seal']['path'])==dict(result_sha256=m['result']['sha256'])
    assert len(expected_intents)==2916
    assert {str(p) for p in (LOCAL/'scores').glob('*/*/intent.json')}==expected_intents
    pending=[]
    for p in (LOCAL/'renders/selected').glob('*/intent.json'):
        if not (p.parent/'result.json').exists():pending.append(p)
    assert len(pending)==1 and pending[0].parent.name=='1971212_deg7'
    assert sorted(p.name for p in pending[0].parent.iterdir())==['intent.json']
    pin(checkpoint['pending_renders'][0]['intent'])
    for path in checkpoint['released_locks']:
        with Path(path).open('a') as lock:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    assert [p.name for p in (OUT/'b1-selected-test/attempts').iterdir()]==['0000']
    print('File/environment/checkpoint hashes passed; checking numeric runtime.',flush=True)
    import torch
    from threadpoolctl import threadpool_limits
    from dataclasses import asdict
    from b1_transfer import LOCK
    from b1_streaming_scores import numeric_runtime
    limits=threadpool_limits(limits=2);torch.set_num_threads(2);torch.manual_seed(20261108)
    assert digest(asdict(LOCK))==r['stft_lock_sha256']
    actual_numeric=numeric_runtime()
    if actual_numeric!=canonical['numeric']:raise RuntimeError('NUMERIC_RUNTIME_MISMATCH: '+json.dumps(actual_numeric,sort_keys=True))
    limits.restore_original_limits()
    result.update(status='PASS',freeze=binding['freeze'],config_sha256=frozen['config_sha256'],environment_sha256=digest(frozen['environment']),pinned_implementations=len(frozen['implementations']),verified_file_hashes=len(checked),completed_samples=972,sealed_metric_requests=2916,pending_metric_intents=0,pending_render='1971212_deg7',attempt='0000',canonical_numeric_runtime_verified=True,checked_files=checked)
except BaseException as exc:
    result['error']=str(exc)
with DEST.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in result.items() if k!='checked_files'}),flush=True)
if result['status']!='PASS':raise SystemExit(1)
