import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,'tools')
from registry_check import check,REQUIRED

def make(tmp_path,fields,sha_valid=True):
 r={k:None for k in REQUIRED};r.update(run_id='old',parent_run_id=None,parameters={},artifacts=[],metrics=[],status='complete');del r['kind'];line=json.dumps(r)
 c={k:None for k in REQUIRED};c.update(run_id='fix',parent_run_id='old',kind='stat',artifacts=[],metrics=[],parameters={'schema_corrections':[{'run_id':'old','original_line_sha256':hashlib.sha256(line.encode()).hexdigest() if sha_valid else 'wrong','fields':fields}]})
 p=tmp_path/'registry.jsonl';p.write_text(line+'\n'+json.dumps(c)+'\n');return check(p)
def test_explicit_missing_kind_valid(tmp_path):assert make(tmp_path,{'kind':'stat'})['status']=='clean'
def test_never_correct_scientific_fields(tmp_path):assert make(tmp_path,{'kind':'stat','t4_hours':0})['status']=='FAIL'
def test_requires_exact_original_row_hash(tmp_path):assert make(tmp_path,{'kind':'stat'},False)['status']=='FAIL'
