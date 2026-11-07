"""User-authorized v13 supersede; retain every original registry byte."""
from common import *

ctx = launch('registry_supersede', 'scripts/v13/repair_registry.py')
rows = [json.loads(line) for line in REGISTRY.read_text().splitlines()]
original = rows[256]
assert original['run_id'] == 'v12_paper'
target = 'docs/v12/CLAIMS_LEDGER.md'
old = next(a for a in original['artifacts'] if a['path'] == target)
commit = subprocess.check_output(['git', 'rev-parse', '1192370'], text=True).strip()
blob = subprocess.check_output(['git', 'show', commit + ':' + target])
assert hashlib.sha256(blob).hexdigest() == old['sha256']
before = sha(REGISTRY)
reason = 'User v13 section2.1 authorizes supersede: commit62edca1 appended audit to claims; preserve original artifact at commit1192370.'
plan = OUT / 'registry-supersede-amendment.json'
put(plan, {'utc': now(), 'authorization': 'docs/v13/PROMPT_v13.md section2.1',
           'registry_before_sha256': before, 'original_run_id': original['run_id'],
           'historical_commit': commit, 'original_artifact': old,
           'current_artifact': artifact(target), 'reason': reason,
           'scientific_values_unchanged': True})
record(ctx, 'v13_claims_supersede_1', [target, plan], parent='v12_paper',
       parameters={'metadata_only': True, 'preserve_original_bytes': True},
       supersedes='v12_paper', supersede_reason=reason,
       superseded_artifacts=[dict(old, historical_commit=commit)])
print(json.dumps({'status': 'supersede_appended', 'original_run_id': 'v12_paper', 'new_run_id': 'v13_claims_supersede_1'}))
