"""Append explicit missing-kind repairs; never rewrite historical rows."""
from common import *
ctx=launch('registry_schema_correction','scripts/v12/correct_registry_schema.py',10)
fixes=[]
for line in REG.read_text().splitlines():
 r=json.loads(line)
 if 'kind' not in r:
  assert r['run_id'] in ['v12_gate_activation','v12_independent_f6','v12_attested_compile']
  fixes.append({'run_id':r['run_id'],'original_line_sha256':hashlib.sha256(line.encode()).hexdigest(),'fields':{'kind':'stat'}})
put(OUT/'registry-schema-correction.json',{'utc':now(),'corrections':fixes,'reason':'v12 common.record accepted kind default stat but omitted serializing it; historical rows retained byte-for-byte; no metric/parameter/launch claim changes','old_common_git_blob':subprocess.check_output(['git','rev-parse','d81e0a0:scripts/v12/common.py'],text=True).strip(),'current_common':artifact('scripts/v12/common.py'),'missing_historical_compile_hash':'not repaired; remains unknown'})
record(ctx,'registry_schema_correction',{'schema_corrections':fixes},[OUT/'registry-schema-correction.json'],split='not_applicable')
print(len(fixes),'explicit kind corrections appended')
