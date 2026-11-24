import hashlib,json,subprocess
from pathlib import Path
import torch
CONFIG = {'account': 'gianghuongtruong', 'pins': [{'suffix': 'k0-stage/result.json', 'sha256': '471b783b1eb2bea86cdf2bfcef70c3789632e8794c2013a26c7250c749925c99'}, {'suffix': 'v29-test-stage/result.json', 'sha256': '734834567b6f7a329c37210254040ba522e4ef28161e64df1aae2eaa3ede4716'}], 'mount_slugs': ['sc203-frozen-assets-20261104', 'sc203-v25-analysis-wheels', 'sc203-v21-pinned-metric-wheels-20261110', 'sc203-v5-offline-assets-20261106', 'sc203-v25-k0-stage-aajayagh-r1', 'sc203-v29-test-stage-r1', 'sc203-v20-visqol-setup-2-localefix-20261110']}
root=Path('/kaggle/input')
results=[]
for pin in CONFIG['pins']:
    found=[p for p in root.rglob('result.json') if str(p).endswith('/'+pin['suffix'])]
    matches=[p for p in found if hashlib.sha256(p.read_bytes()).hexdigest()==pin['sha256']]
    results.append(dict(suffix=pin['suffix'],expected_sha256=pin['sha256'],pass_=bool(matches)))
mounts={slug:any(p.is_dir() for p in root.rglob(slug)) for slug in CONFIG['mount_slugs']}
gpu_names=[torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
ok=torch.cuda.is_available() and bool(gpu_names) and all(mounts.values()) and all(r['pass_'] for r in results)
record=dict(status='PASS' if ok else 'FAIL',account=CONFIG['account'],gpu_names=gpu_names,
    cuda_available=torch.cuda.is_available(),torch_version=torch.__version__,mounts=mounts,pins=results,
    scientific_compute=False,audio_decoded=False)
Path('/kaggle/working/sc203-account-bootstrap.json').write_text(json.dumps(record,indent=2))
print(json.dumps(record))
assert ok,'Account bootstrap failed'
