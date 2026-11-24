"""Recover an interrupted documentation checkpoint without repeating remote work."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
assert not Path('STOP').exists()
assert shutil.disk_usage('.').free >= 50_000_000_000
stamp = utc().replace(':', '')
dest = base / 'v23/checkpoint-recovery' / stamp
backup = Path('.qa/v21/checkpoint-recovery') / stamp
dest.mkdir(parents=True, exist_ok=False)
backup.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 local checkpoint recovery: authority=D-0 and fix-1; '
         'duplicate check=original recipient receipts, final CPU results and staged index; '
         'account=none/quota=0 GPU. Preserve staged bytes and original failed logs; '
         'no remote request, scientific rerun or authorization duplication.')
allowed = ('docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md',
           str(base / 'v21/state-checkpoints') + '/', str(base / 'v23/f0-recipient-probes') + '/')
with (base / 'local-only/watch/v21-state.lock').open('a') as state_lock:
    fcntl.flock(state_lock, fcntl.LOCK_EX)
    with (base / 'local-only/watch/git-publication.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        paths = [p.decode() for p in subprocess.check_output(
            ['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0') if p]
        assert paths and all(p.startswith(allowed) for p in paths)
        rows = []
        for name in paths:
            data = subprocess.check_output(['git', 'show', ':' + name])
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            rows.append(dict(path=name, staged_sha256=hashlib.sha256(data).hexdigest(),
                             current_sha256=sha(name)))
        subprocess.run(['git', 'restore', '--staged', '--', *paths], check=True)

pins = {}
for rel in ('v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/fgd-f0-cpu-r1-v22/collected-summary/fgd-f0/result.json',
            'v20b/dft-f0-cpu-r1-v22/collected-summary/dft-f0/result.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json'):
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
for arm in ('fgd', 'dft'):
    result = read(base / ('v20b/' + arm + '-f0-cpu-r1-v22/collected-summary/' + arm + '-f0/result.json'))
    assert result['fixed_steps_complete'] and result['steps'] == 77 and result['metric_calls'] == 0
fgd = base / 'v20b/fgd-f0-render-01-v23'
assert not (fgd / 'submission.json').exists() and not (fgd / 'submission-intent.json').exists()
assert read(fgd / 'submission-result.json')['error_type'] == 'BlockingIOError'
for name in ('probe-mnhcutephoomaique-r1-v23.log', 'probe-sirvesta128-r1-v23.log',
             'prepare-shared-inputs-v23.log', 'submit-fgd01-afterlock-v23b.log'):
    raw = (Path('.qa/v21/scripts') / name).read_text()
    (dest / name).write_text(raw.replace(str(Path.home()), '<HOME>'))
record = dict(utc=utc(), status='PRESERVED_INDEX_AND_ORIGINAL_REMOTE_EVIDENCE',
              diagnosis='A local index.lock collision interrupted one commit; later checkpoint/re-entry guards refused the staged or dirty state before remote actions.',
              staged=rows, pins=pins, free_bytes=shutil.disk_usage('.').free,
              fgd_render_first_submit_pending=True, metrics=0, remote_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — D-0 continuation after handoff\n\n'
        '| Item | State | Evidence |\n|---|---|---|\n'
        '| Phase R, provenance, v22 research/designs/validity/baselines | DONE | Prior committed reports; Phase R analysis/audit hashes rechecked. |\n'
        '| W.1 exact sampler; W.2 private cache and mounted hashes | DONE | Original PASS receipts rechecked; no rerun. |\n'
        '| W.3 research/outline/encoder-X contracts | DONE for preparation | Original remote 13/13 tests; pinned-weight profile and F1 integration pending. |\n'
        '| FGD and DFT CPU training | DONE | Both original final results: exactly 77 steps, zero metric calls. |\n'
        '| F0 quality and FGD sanity | IN PROGRESS | DFT first render submitted; FGD first dispatch failed locally before remote intent. Remaining partitions not submitted. |\n'
        '| Private distribution | IN PROGRESS | Checkpoint grants verified; some baseline input grants still required. |\n'
        '| Pareto frontier | IN PROGRESS | First three original owners collected; fourth prepared, not submitted. |\n'
        '| W.4/W.5/W.6 and operations | IN PROGRESS | Kaggle-only compute, eight profiles, disk guard and watcher retained. |\n'
        '| F1/G-F1/ablations/seeds/fANOVA and V.6 switch | NOT STARTED | F0 quality gates pending; existing dev latents retained. |\n'
        '| F2 freeze/prereg/final report | NOT STARTED | F1 remains gated; fresh-test scoring forbidden. |\n\n'
        'Local Git checkpoint collision repaired without repeating any remote action. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
extras = [p for p in paths if p not in ('docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md')]
extras += [dest, doc,
    base / 'v23/f0-recipient-probes/sirvesta128-2026-11-11T211200.800867+0000',
    base / 'v21/state-checkpoints/2026-11-11T211523.811316+0000/evidence.json']
progress('RESULT v23/D-0 checkpoint recovery: both original 77-step CPU results verified; '
         'FGD render remains never submitted; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile F0 continuation and interrupted checkpoints',
           'Poll the original DFT render; finish the original FGD first submission after its local-only lock failure. '
           'Prepare private shared-input grants, verify recipients, and distribute only unsubmitted dev partitions. '
           'All compute stays on Kaggle; F0 quality and F1/F2 remain gated.', extras)
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))))
