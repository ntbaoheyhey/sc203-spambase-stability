"""Prepare one memory-allocation-only recovery; no network or inference."""
from common import *
import shutil
ctx=launch('apollo-allocator-prepare','scripts/v15/prepare_apollo_allocator.py',device='local-packaging')
guard=mutex('second-model-preparation')
old=OUT/'second-model/gpu-attempt-a1';folder=OUT/'second-model/gpu-attempt-a2';folder.mkdir()
failure=read(old/'collected-hostfix/failure.json');assert failure['type']=='OutOfMemoryError'
assert read(old/'collected-hostfix/collection-result.json')['manifest_verified']
prepared=read(old/'prepared.json');assert sha(prepared['script']['path'])==prepared['script']['sha256']
source=Path(prepared['script']['path']).read_text()
needle="HARD_SECONDS = 2700\n"
assert source.count(needle)==1
source=source.replace(needle,needle+"os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'\n")
source=source.replace("'metrics_computed':False})","'metrics_computed':False,'allocator':os.environ['PYTORCH_CUDA_ALLOC_CONF']})",1)
compile(source,'run.py','exec')
with (folder/'run.py').open('x') as f:f.write(source)
for name in ['spec.json','kernel-metadata.json']:shutil.copyfile(old/name,folder/name)
put(folder/'prepared.json',{'utc':now(),'script':artifact(folder/'run.py'),'metadata':artifact(folder/'kernel-metadata.json'),
    'spec':artifact(folder/'spec.json'),'parent_script':prepared['script'],'recovery_lock':artifact(DOCS/'WS4_ALLOCATOR_RECOVERY.md'),
    'changes':['expandable_segments:True before import','record allocator in runtime'],
    'input_checkpoint_model_math_unchanged':True,'expected_kernel_version':2,'further_retry_allowed':False})
record(ctx,'v15_apollo_allocator_prepare',[folder/'prepared.json',folder/'spec.json',folder/'kernel-metadata.json',folder/'run.py',DOCS/'WS4_ALLOCATOR_RECOVERY.md'])
