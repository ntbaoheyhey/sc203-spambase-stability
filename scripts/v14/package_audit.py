"""Publish redacted derivatives while preserving every original byte."""
from common import *
ctx=launch('packaging-audit','scripts/v14/package_audit.py');stop()
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('guard','tools/precommit_integrity.py');mod=module_from_spec(spec);spec.loader.exec_module(mod)
tracked=subprocess.check_output(['git','ls-files','-z']).decode().split('\0');rows=[]
for name in filter(None,tracked):
 p=Path(name)
 if p.suffix!='.log' or not p.exists():continue
 findings=mod.text_findings(p.read_bytes())
 if not findings:continue
 dest=p.with_name(p.stem+'.v14.redacted.log')
 if dest.exists():raise FileExistsError(str(dest))
 text=redact(p.read_text(errors='replace'));assert not mod.text_findings(text.encode())
 with dest.open('x') as f:f.write(text)
 rows.append({'original':artifact(p),'derivative':artifact(dest),'already_in_local_commit':True,'pushed_before_v14':subprocess.run(['git','cat-file','-e','eb63c7c:'+name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode==0,'findings':findings})
base=subprocess.check_output(['git','show','HEAD:registry/runs.jsonl'])
put(OUT/'registry-segment-link.json',{'utc':now(),'base_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'base_registry_sha256':hashlib.sha256(base).hexdigest(),'base_rows':len(base.splitlines()),'inherited_local_registry':artifact('registry/runs.jsonl'),'inherited_rows':len(Path('registry/runs.jsonl').read_bytes().splitlines()),'segment':'registry/v14-runs.jsonl','reason':'Preserve inherited uncommitted registry lines byte-for-byte; one has absolute path. Do not push it. Versioned append-only segment contains v14 runs.','s8_supersede_run_id':'v13_claims_supersede_1','s8_original_commit':'1192370260735f2aae37d1a056df652a84068441'})
put(OUT/'redaction-manifest.json',{'utc':now(),'originals_preserved':True,'history_rewrite':False,'files':rows})
record(ctx,'v14_packaging_audit',[OUT/'registry-segment-link.json',OUT/'redaction-manifest.json'],artifacts_unused=None)
print(json.dumps({'redacted_derivatives':len(rows),'originals_preserved':True}))
