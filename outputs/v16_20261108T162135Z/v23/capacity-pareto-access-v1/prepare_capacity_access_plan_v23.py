"""Bind private readers for five never-submitted Pareto capacity owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/capacity-pareto-access-v1'
assert not dest.exists()
names = ['blend-score-owner-13-capacity-v23',
         'blend-score-pq-owner-04-capacity-v23',
         'blend-score-pq-owner-12-capacity-v23',
         'blend-score-pq-owner-23-capacity-v23',
         'blend-score-pq-owner-31-capacity-v23']
jobs = []
pins = []
for name in names:
    folder = base / 'v20b' / name
    assert not (folder / 'submission-intent.json').exists()
    assert not (folder / 'submission.json').exists()
    p = folder / 'spec.json'
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
    spec = read(p)
    assert not spec['gpu']
    assert spec['account'] in {'tnpham1710', 'cementtttt', 'vientaifjs', 'tietietie', 'aajayagh'}
    sources = [r for r in spec['kernels'] if r.startswith('sirvesta128/')]
    assert len(sources) == 1
    jobs.append(dict(account=spec['account'], folder=str(folder), source_refs=sources))
    pins.append(dict(path=str(p), sha256=sha(p)))
progress('PRE-STEP v23/capacity input grants plan: authority=W.6 and existing private SC203 distribution authorization; duplicate check=five immutable capacity owners have no submission or intent, original frozen request owners preserved; accounts=eight-profile scope/CPU/GPU=0. Bind exact original render inputs for private Viewer access only; no job, scientific call, audio transfer or public visibility.')
dest.mkdir(parents=True)
plan = dest / 'grant-plan.json'
plan.write_text(json.dumps(dict(jobs=jobs), indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_EXACT_CAPACITY_INPUT_GRANTS', documents=docs,
              plan=dict(path=str(plan), sha256=sha(plan)), specs=pins,
              permission_writes=0, jobs=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — capacity owner private render access\n\n'
        '- Item: tnpham1710 cannot yet read the original private sirvesta128 render for Pareto owner 13; the earlier STATE next action claiming verified access was stale. No scorer was submitted.\n'
        '- Evidence: `outputs/v16_20261108T162135Z/v23/parallel-input-access/2026-11-12T125802.699104+0000/receipt.json` (HTTP403 after verified datasets and compact plan); exact five-owner access plan: `' + str(plan) + '`.\n'
        '- Attempts: one metadata readback, zero remote scientific attempts for these five owners.\n'
        '- Next: preserve owners, versions and all existing bindings; grant exact approved private readers, then verify recipient access before the single submission.\n'
        '- User decision: none; private SC203 input sharing and CPU distribution are already authorized.\n')
progress('RESULT v23/capacity input grants plan prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 bind exact private readers for deferred Pareto owners',
           'Apply the five committed private Viewer grants with original owner/version readback; verify every recipient input, then first-submit unique owners in free CPU slots. Preserve running F0 gates and all seals.',
           [dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), plan=str(plan), sources=sorted({r for j in jobs for r in j['source_refs']}))))
