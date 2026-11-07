"""Validate the append-only v11 index of historical registries and new runs."""
import argparse,hashlib,json,pathlib,re
P=pathlib.Path
REQUIRED={'run_id','parent_run_id','phase','kind','commit_sha','script_sha256_at_launch','device','wall_s','t4_hours','rtf','seed','parameters','split','metrics','artifacts','status'}
def sha(p):
 h=hashlib.sha256()
 with P(p).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def check(path):
 lines=[l for l in P(path).read_text().splitlines() if l];rows=[json.loads(l) for l in lines];ids=set();errors=[]
 # Explicit append-only schema corrections may fill only a missing kind.
 # Original JSONL bytes and experiment values remain untouched.
 amendments={}
 for row in rows:
  for fix in row.get('parameters',{}).get('schema_corrections',[]):
   target=fix.get('run_id');fields=fix.get('fields',{})
   if target in amendments or set(fields)!={'kind'} or fields['kind'] not in {'stat','figure','ablation','hpo_trial','metric','inference','train'}:
    errors.append(['correction','invalid_or_duplicate',target]);continue
   amendments[target]=fix
 for n,r in enumerate(rows):
  fix=amendments.get(r.get('run_id'))
  if fix:
   if 'kind' in r or hashlib.sha256(lines[n].encode()).hexdigest()!=fix.get('original_line_sha256'):
    errors.append(['correction','target_not_missing_or_hash_mismatch',r.get('run_id')]);continue
   r.update(fix['fields'])
 for target in amendments:
  if not any(r.get('run_id')==target for r in rows):errors.append(['correction','unknown_target',target])
 for n,r in enumerate(rows,1):
  if REQUIRED-r.keys():errors.append([n,'missing fields',sorted(REQUIRED-r.keys())])
  rid=r.get('run_id')
  if rid in ids:errors.append([n,'duplicate id',rid])
  parent=r.get('parent_run_id')
  if parent is not None and parent not in ids:errors.append([n,'missing prior parent',parent])
  ids.add(rid)
  if r.get('kind')=='hpo_trial' and (not r.get('parameters',{}).get('search') or 'estimator_defaults' not in r.get('parameters',{})):errors.append([n,'incomplete HPO parameters'])
  for a in r.get('artifacts',[])+r.get('metrics',[]):
   p=P(a['path'])
   if p.is_absolute() or '..' in p.parts:errors.append([n,'absolute/escaping path',str(p)]);continue
   if not p.is_file() or sha(p)!=a['sha256']:errors.append([n,'artifact missing/hash mismatch',str(p)])
  if re.search(r'/(?:Users|home|kaggle|private|tmp)/',json.dumps(r)):errors.append([n,'absolute path in record'])
 return {'status':'clean' if not errors else 'FAIL','rows':len(rows),'errors':errors,'registry_sha256':sha(path)}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--registry',default='registry/runs.jsonl');a.add_argument('--out');args=a.parse_args();r=check(args.registry)
 if args.out:
  with P(args.out).open('x') as f:json.dump(r,f,indent=2);f.write('\n')
 print(json.dumps(r));raise SystemExit(bool(r['errors']))
