"""Cross-check the global FAD calculation against frozen 1,400-sample results."""
import csv,json,sys
from pathlib import Path
import numpy as np
from scipy.linalg import sqrtm
A=Path('D:/SonicMaster_Reproducing/artifacts/14_run7000/autopilot')
H=Path('D:/SonicMaster_Reproducing/artifacts/07_run1400')
O=A.parent/'evaluation'/'fad_pq'
sys.path.insert(0,str(A))
from common import read,save,stamp
manifest={r['sample_id']:r for r in csv.DictReader((H/'manifest1400.csv').open(encoding='utf-8-sig'))}
stored={(r['group'],r['branch']):r['fad_clap'] for r in read(H/'evaluation'/'fad_pq'/'fad_clap.json')['rows']}
with np.load(H/'evaluation'/'fad_pq'/'clap_embeddings.npz',allow_pickle=False) as z:
 emb={k:np.asarray(z[k],dtype=np.float64) for k in z.files}
 result={}
 for group,ids in [('single',[sid for sid,r in manifest.items() if int(r['num_degradations'])==1]),
                   ('double_triple',[sid for sid,r in manifest.items() if int(r['num_degradations']) in (2,3)]),
                   ('all',list(manifest))]:
  ref=np.stack([emb[f"{manifest[sid]['source_id']}::clean"] for sid in ids]);m1=ref.mean(0);s1=np.cov(ref,rowvar=False)
  for branch in ('input','vae','sonicmaster'):
   pred=np.stack([emb[f'{sid}::{branch}'] for sid in ids]);m2=pred.mean(0);s2=np.cov(pred,rowvar=False)
   cm=sqrtm(s1@s2)
   if np.iscomplexobj(cm):cm=cm.real
   value=float((m1-m2)@(m1-m2)+np.trace(s1+s2-2*cm))
   delta=abs(value-stored[group,branch]);result[f'{group}/{branch}']=delta
   assert delta<1e-6,(group,branch,delta)
save(O/'historical_formula_verification.json',{'at':stamp(),'status':'verified',
 'max_abs_difference':max(result.values()),'per_group_branch_abs_difference':result})
print('verified',max(result.values()))
