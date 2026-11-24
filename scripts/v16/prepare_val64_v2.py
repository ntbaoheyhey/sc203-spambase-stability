"""Keep model symlinks and source clone outside committed notebook outputs."""
from common import *
import base64,zlib

ctx=launch('prepare-val64-v2','scripts/v16/prepare_val64_v2.py')
folder=OUT/'kaggle-val64';old=read(folder/'prepared.json')
assert sha(old['script']['path'])==old['script']['sha256']
spec=read(old['spec']['path'])
script=Path('scripts/v16/val64_kernel.py').read_text().replace('__VAL_PAYLOAD__',
    base64.b64encode(zlib.compress(json.dumps(spec).encode())).decode())
compile(script,'run-v2.py','exec')
p=OUT/'local-only/kaggle-val64/run-v2.py'
with p.open('x') as f:f.write(script)
prepared=dict(old,utc=now(),script=artifact(p),previous_preparation=artifact(folder/'prepared.json'),
    correction='Model/source runtime is temporary, outside notebook output; data/config unchanged.')
put(folder/'prepared-v2.json',prepared)
record(ctx,'v16_prepare_val64_v2',[folder/'prepared-v2.json'],status='prepared_not_submitted',split='official_val',seed=0)
