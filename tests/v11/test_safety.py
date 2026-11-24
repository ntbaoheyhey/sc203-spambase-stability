import importlib.util,json,pathlib,re
import pytest
spec=importlib.util.spec_from_file_location('safety','scripts/v11/safety.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
spec2=importlib.util.spec_from_file_location('registry_check','tools/registry_check.py');r=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(r)
@pytest.mark.parametrize('spent,estimate,ok',[(30,4,True),(30,4.00001,False),(34,0,True),(34,.1,False),(float('nan'),1,False),(-1,1,False)])
def test_gate(spent,estimate,ok):assert s.may_submit(charged=spent,estimate_with_margin=estimate,intent={'id':'fixture'},authorized=True)==ok

def test_no_intent_or_permission():
 assert not s.may_submit(charged=0,estimate_with_margin=1,intent=None,authorized=True)
 assert not s.may_submit(charged=0,estimate_with_margin=1,intent={'id':'fixture'},authorized=False)

def test_old_scientific_locks_unchanged():
 a=json.loads(pathlib.Path('outputs/v11_20261107T134644Z/gate-amendment-PROPOSED-20261107T1352Z.json').read_text())
 for p,v in a['locks_unchanged'].items():
  assert r.sha(p)==v['sha256']
  for p,h in v['dependencies'].items():assert r.sha(p)==h

def test_new_output_sanitized():
 roots=['docs/v11','outputs/v11_20261107T134644Z']
 bad=[]
 for root in roots:
  for p in pathlib.Path(root).rglob('*'):
   if p.is_file() and p.suffix in ['.json','.jsonl','.md','.log','.csv','.txt']:
    text=p.read_text(errors='replace')
    if re.search(r'/(?:Users|home)/[A-Za-z0-9_]+/|/(?:kaggle|private/tmp)/[A-Za-z0-9_]+|\b(?:ghp_|hf_|sk-)[A-Za-z0-9]{16,}',text):bad.append(str(p))
 assert not bad,bad

def test_registry_rejects_duplicate_and_missing(tmp_path):
 p=tmp_path/'r.jsonl';p.write_text('{"run_id":"a"}\n{"run_id":"a","parent_run_id":"missing","kind":"hpo_trial"}\n');out=r.check(p)
 assert out['status']=='FAIL' and any('duplicate' in x[1] for x in out['errors']) and any('missing prior' in x[1] for x in out['errors'])
