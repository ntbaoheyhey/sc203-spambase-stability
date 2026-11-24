"""Bind approved private readers of the existing compact frozen-plan notebook."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/compact-plan-private-readers-v1'
assert not dest.exists()
source = base / 'v20b/blend-plan-compact-v23/submission.json'
binding = base / 'v23/frozen-pareto-score-binding-v1/receipt.json'
for path in (source, binding):
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
ref = read(source)['ref'].removeprefix('/code/')
owner = ref.split('/')[0]
allowed = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
recipients = sorted({j['account'] for j in read(binding)['jobs']} - {owner})
assert set(recipients) < allowed and owner in allowed
progress('PRE-STEP v23/compact plan private readers: authority=V change2/W.6/private SC203 sharing; duplicate check=original compact notebook and frozen 55-owner binding; account=' + owner + '/GPU=0. Prepare only existing private notebook Viewer grants for approved scorer recipients; no job, metric, publication or invitation.')
dest.mkdir(parents=True)
plan = dict(utc=utc(), source=dict(path=str(source), sha256=sha(source)),
            binding=dict(path=str(binding), sha256=sha(binding)),
            jobs=[dict(account=a, source_refs=[ref]) for a in recipients])
(dest / 'grant-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/compact private reader plan prepared; source=' + ref + '; evidence=' + str(dest / 'grant-plan.json'))
checkpoint('v23 prepare private compact-plan readers',
           'Apply the single compact-plan private Viewer grant and verify recipient inputs; submit only uniquely assigned unscored recoveries. Preserve running F0 and Pareto jobs.', [dest])
print(json.dumps(dict(plan=str(dest / 'grant-plan.json'), source=ref, recipients=recipients)))
