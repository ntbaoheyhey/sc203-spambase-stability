"""Select the first published validation keyboard target before looking at audio."""
import hashlib
import json
from pathlib import Path
from remotezip import RemoteZip
import soundfile as sf
import numpy as np

out=Path('results/v2/keyboards-control-20261102');out.mkdir(parents=True,exist_ok=False)
url='https://huggingface.co/datasets/yongyizang/MSRBench/resolve/1b7087548d99cda8cec39be8525532bf67cce2af/Keyboards.zip'
z=RemoteZip(url,timeout=45);names=z.namelist();targets=sorted(n for n in names if '/target/' in n and n.endswith('.flac'))
target=targets[0];label=Path(target).stem;mix=next(n for n in names if n.endswith('/'+label+'_DT0.flac'))
rows=[]
for role,name in [('mixture',mix),('target',target)]:
    raw=z.read(name);path=out/'audio'/(role+'.flac');path.parent.mkdir(exist_ok=True);path.write_bytes(raw)
    x,sr=sf.read(path,always_2d=True)
    rows.append({'role':role,'archive_member':name,'relative_path':path.as_posix(),'sha256':hashlib.sha256(raw).hexdigest(),'sr':sr,'frames':len(x),'rms_dbfs':float(20*np.log10(max(np.sqrt(np.mean(x*x)),1e-15))),'peak':float(np.abs(x).max())})
z.close()
(out/'selection.json').write_text(json.dumps({'selection_rule':'first target filename lexicographically, DT0, fixed before audio inspection','source_url':url,'split':'validation','demo_target':False,'files':rows},indent=2)+'\n')
print(json.dumps(rows,indent=2))
