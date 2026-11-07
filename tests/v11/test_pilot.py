import sys,json,pathlib
import numpy as np
sys.path.insert(0,'scripts/v11')
from pilot import snap,composite,features

def test_alpha_cap_and_boundary():
 assert snap([-1,.125,.126,1.9],1).tolist()==[0,0,1,4]
 assert snap([1.9],1.25).tolist()==[5]

def test_composite_pq_penalty_and_direction():
 y=np.zeros((2,6,5));y[:,:,0]=np.arange(6);y[:,:,1]=-np.arange(6);y[:,:,2]=-np.arange(6)
 assert composite(y,0).argmin(1).tolist()==[5,5]
 y[:,5,4]=-2
 assert composite(y,2).argmin(1).tolist()==[4,4]

def test_split_disjoint_and_fold_coverage():
 s=json.loads(pathlib.Path('outputs/v11_20261107T134644Z/split-final.json').read_text());ids=[r['source_id'] for r in s['rows']]
 assert len(ids)==len(set(ids))==474
 assert s['counts']=={'train':247,'val':82,'test':83,'quarantine_consumed':62}
 old=set(s['overlap_consumed_test'])
 assert not old & {r['source_id'] for r in s['rows'] if r['v11_split']!='quarantine_consumed'}
 folds=s['pilot_folds'];assert len(folds)==64 and len({r['source_id'] for r in folds})==64
 for f in range(5):
  train={r['source_id'] for r in folds if r['fold']!=f};val={r['source_id'] for r in folds if r['fold']==f}
  assert train.isdisjoint(val) and len(train|val)==64 and len(val)>0
