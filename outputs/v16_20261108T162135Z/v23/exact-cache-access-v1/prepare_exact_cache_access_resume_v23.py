"""Reconcile inherited exact transport and prepare private cache readers only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/exact-cache-access-v1'
assert not dest.exists()
allowed = {'aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique',
           'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

failed = pin(base / 'v23/parallel-input-access/2026-11-12T101901.604982+0000/receipt.json')
denial = read(failed['path'])
assert denial['status'] == 'PARKED_PARALLEL_INPUT_ACCESS' and denial['http_status'] == 403
cache_identity = pin(base / 'v20b/metric-cache-export/submission.json')
cache_ref = read(cache_identity['path'])['ref'].removeprefix('/code/')
owner = cache_ref.split('/')[0]
assert owner in allowed
binding = pin(base / 'v23/frozen-pareto-score-binding-v1/receipt.json')
bound = read(binding['path'])['jobs']
recipients = sorted({row['account'] for row in bound} - {owner})
assert set(recipients) <= allowed and 'lquangnhtt' in recipients
exact = base / 'v20b/blend-score-owner-01-exact-r1-v23'
assert not (exact / 'submission-intent.json').exists()
assert not (exact / 'submission.json').exists()
assert cache_ref in read(pin(exact / 'spec.json')['path'])['kernels']
certificate = pin(base / 'v20b/blend-plan-exact-small-v23/collected/exact-launch-contracts/result.json')
proof = read(certificate['path'])
assert proof['status'] == 'PASS_EXACT_PARETO_LAUNCH' and proof['tests'] == 34
assert proof['errors'] == proof['failures'] == 0
progress('PRE-STEP v23/exact-cache access reconciliation: authority=D-0/W.6/5b and existing private SC203 sharing; duplicate check=committed 34-test certificate, frozen request owners, original HTTP403 and no recovery intent; accounts=approved frozen Pareto recipients/GPU=0. Preserve original cache and all scores; prepare private readers only, without a remote write or job.')
dest.mkdir(parents=True)
plan = dict(utc=utc(), reason='Original model cache required by frozen unique Pareto scorers',
            source_identity=cache_identity, frozen_binding=binding,
            jobs=[dict(account=a, source_refs=[cache_ref]) for a in recipients])
(dest / 'grant-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
record = dict(utc=utc(), status='PREPARED_PRIVATE_CACHE_ACCESS', documents=docs,
              original_denial=failed, certificate=certificate, source_identity=cache_identity,
              recipients=recipients, jobs=0, metrics=0, gpu_hours=0, permission_writes=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
report = Path('docs/v23/RECONCILE_v23.md')
with report.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — exact Pareto continuation and cache access\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R; W.1 replay; W.2 prepared cache; W.3 research, contracts/profile | DONE | Retain original committed hashes and results. |\n'
        '| Matched CPU F0 training, renders and all 38 score collections | DONE | Preserve original 77-step CPU pair and metric seals. |\n'
        '| Independent F0 gate analyses | IN PROGRESS | Original jobs still RUNNING in the latest active-pareto-polls receipt; do not resubmit. |\n'
        '| Frozen Pareto ownership and exact transport | DONE | Original joint freeze plus 34/34 exact-transport tests; zero metric calls in certificate. |\n'
        '| Pareto unique scorer recovery | IN PROGRESS | Model-cache input added, but recipient readback returned 403; verify private access before first submission. |\n'
        '| Full Pareto report; G-F1; two-seed robustness; F2 | NOT STARTED | Full support and unchanged independent stage gates remain required. |\n'
        '| W.4-W.6 operations | IN PROGRESS | Kaggle-only computation; Mac orchestration and small metadata only. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. The inherited STATE instruction to submit was conditional and its input-verification receipt was PARKED, so it did not authorize launch. No amendment, metric or running job repeated.\n')
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — exact Pareto original cache access\n\n'
        '- Item: original metric-cache-export is hash-bound but the lquangnhtt recipient received HTTP403.\n'
        '- Evidence: `' + failed['path'] + '` and `' + str(dest / 'receipt.json') + '`.\n'
        '- Attempts: one private readback, zero recovery submissions and zero new metric calls.\n'
        '- Next alternative: preserve owner/version/hash; add only approved frozen SC203 recipients as private readers and verify recipient access before launch.\n'
        '- User decision: none; private SC203 input sharing is already authorized.\n')
progress('RESULT v23/exact-cache access reconciled; private reader plan prepared, not applied; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile exact Pareto cache access',
    'Apply the exact-cache-access-v1 private reader plan once, read back exact scorer inputs, then submit only its verified never-submitted recovery. Keep original F0 gates and request seals intact.',
    [dest, report, blocked])
print(json.dumps(dict(status=record['status'], plan=str(dest / 'grant-plan.json'), recipients=recipients)), flush=True)
