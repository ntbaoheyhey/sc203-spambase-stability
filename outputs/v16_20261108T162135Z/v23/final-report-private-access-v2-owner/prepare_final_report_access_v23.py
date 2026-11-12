"""Pin exact completed report exports for one private SC203 recipient."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/final-report-private-access-v2-owner'
assert not dest.exists()
recipient = 'sirvesta128'
critical = jobs / 'blend-plan-report-metadata-pcm16-v23'
assert read(critical / 'spec.json')['account'] == 'lquangnhtt'
assert read(critical / 'summary-collection.json')['status'] == 'COMPLETE'
folders = [jobs / 'blend-plan-report-metadata-pcm16-v23']
folders += sorted(p for p in jobs.glob('blend-plan-*-seals-*-v23')
    if ('-pcm16-' in p.name or p.name.startswith('blend-plan-pareto-seals-'))
    and (p / 'summary-collection.json').exists()
    and read(p / 'summary-collection.json')['status'] == 'COMPLETE')
pins, refs = [], []
for folder in folders:
    for name in ('spec.json', 'submission.json', 'summary-collection.json'):
        p = folder / name
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes(), p
        pins.append(dict(path=str(p), sha256=sha(p)))
    sub = read(folder / 'submission.json')
    assert sub['version'] == 1
    ref = sub['ref'].removeprefix('/code/')
    if ref.split('/')[0] != recipient:
        refs.append(ref)
refs = sorted(refs)
critical_ref = read(critical / 'submission.json')['ref'].removeprefix('/code/')
progress('PRE-STEP v23/final-report private access plan: authority=V change2/W.6/5b and existing SC203 private sharing; duplicate check=completed immutable exports, original recipient denials, no prior plan or grant for these new sources; account=none/GPU=0. Prepare minimum recipient Viewer plan only; preserve original identities, privacy and evidence.')
dest.mkdir(parents=True)
plan = dict(utc=utc(), reason='Exact completed original JSON exports for the final Pareto report',
            jobs=[dict(account=recipient, source_refs=refs)], pins=pins)
(dest / 'grant-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
record = dict(utc=utc(), documents=docs, status='PREPARED_PRIVATE_FINAL_REPORT_INPUT_PLAN',
    recipient=recipient, inputs=len(refs), first_ref=critical_ref, first_index=refs.index(critical_ref),
    jobs=0, metric_calls=0, statistical_calls=0, permission_writes=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/final-report private access plan retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare minimum private final report access',
    'Apply and read back the exact new lquangnhtt metadata Viewer grant to sirvesta128 once, preserving the denied outward sirvesta128 grant. Verify remaining report sources before final binding. Continue original F0 and Pareto jobs.', [dest])
print(json.dumps(record), flush=True)
