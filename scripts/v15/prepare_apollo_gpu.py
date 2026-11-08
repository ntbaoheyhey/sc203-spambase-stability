"""Prepare and hash one private GPU attempt without making network calls."""
from common import *
import base64
import io
import zipfile

ctx=launch('apollo-gpu-prepare','scripts/v15/prepare_apollo_gpu.py',device='local-packaging')
guard=mutex('second-model-preparation')
assert read(OUT/'second-model/cpu-stop-result.json')['stopped']
preflight=read(OUT/'second-model/gpu-preflight/second-model-gpu-input-lquangnhtt-sdkfix1/result.json')
assert preflight['status']=='verified_private_inventory'
assets=read(OUT/'second-model/assets.json')
for pin in assets['sources']:assert sha(pin['path'])==pin['sha256']
selection=read(OUT/'second-model/selection.json')
assert selection['selected']==['Apollo','Loudness_DSP']
archive=Path('outputs/v5_panel_20261106T025157Z/accounts/lquangnhtt/sc203-development-20261106/payload/SC203_development.bin')
proof=read(archive.parent.parent/'verified.json')
expected=proof['files'][archive.name]['sha256']
assert sha(archive)==expected
rows=sorted(read(V12/'pilot-rows.json'),key=lambda r:str(r['source_id']))
known=read(V12/'pilot-inputs.json')['files']
original=Path('outputs/v5_panel_20261106T025157Z/b1/download/outputs/v5_panel_20261106T025157Z/b1/panel/audio')
inputs=[]
with zipfile.ZipFile(archive) as z:
    for row in rows:
        stop();name='sc203_run/audio/'+row['id']+'/input.flac'
        expected_input=known[str(original/row['id']/'input.flac')]
        assert hashlib.sha256(z.read(name)).hexdigest()==expected_input
        inputs.append({'id':row['id'],'source_id':row['source_id'],'archive_input':name,'input_sha256':expected_input})
folder=OUT/'second-model/gpu-attempt-a1';folder.mkdir()
code={}
for name in ['base_model.py','apollo.py']:
    code['apollo/'+name]=(OUT/'local-only/apollo/look2hear/models'/name).read_bytes()
spec={'utc':now(),'checkpoint_url':'https://huggingface.co/JusperLee/Apollo/resolve/'+assets['revision']+'/pytorch_model.bin',
    'checkpoint_sha256':assets['checkpoint']['sha256'],'input_archive_sha256':expected,
    'rows':inputs,'code_hashes':{n:hashlib.sha256(data).hexdigest() for n,data in code.items()},
    'selection':artifact(OUT/'second-model/selection.json'),'execution_route':artifact(DOCS/'WS4_EXECUTION_ROUTE_GPU.md'),
    'metrics_device':'CPU after collection','model_device':'NvidiaTeslaT4','hard_timeout_seconds':2700,
    'max_allocated_t4_runtime_hours':1.5,'margin_gate_hours':1.875,'ws4_cap_hours':2.0,'new_tuning':False}
put(folder/'spec.json',spec)
bundle=io.BytesIO()
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
    z.write(folder/'spec.json','spec.json')
    for name,data in code.items():z.writestr(name,data)
data=bundle.getvalue()
with (folder/'bundle.zip').open('xb') as f:f.write(data)
script=Path('scripts/v15/apollo_gpu_kernel.py').read_text().replace('__BUNDLE__',base64.b64encode(data).decode()).replace('__BUNDLE_SHA__',hashlib.sha256(data).hexdigest())
compile(script,'run.py','exec')
with (folder/'run.py').open('x') as f:f.write(script)
meta={'id':'lquangnhtt/sc203-v15-apollo-20261108-a1','title':'sc203 v15 apollo 20261108 a1','code_file':'run.py',
    'language':'python','kernel_type':'script','is_private':True,'enable_gpu':True,'enable_internet':True,
    'machine_shape':'NvidiaTeslaT4','dataset_sources':[preflight['dataset']], 'competition_sources':[], 'kernel_sources':[]}
put(folder/'kernel-metadata.json',meta)
put(folder/'prepared.json',{'utc':now(),'status':'prepared_not_submitted','script':artifact(folder/'run.py'),
    'metadata':artifact(folder/'kernel-metadata.json'),'spec':artifact(folder/'spec.json'),'bundle_sha256':hashlib.sha256(data).hexdigest(),
    'sources':64,'cpu_worker_stopped':artifact(OUT/'second-model/cpu-stop-result.json')})
record(ctx,'v15_apollo_gpu_prepare',[folder/'prepared.json',folder/'spec.json',folder/'kernel-metadata.json',folder/'run.py',DOCS/'WS4_EXECUTION_ROUTE_GPU.md'])
