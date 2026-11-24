"""Reconcile original owner identities and small receipts, without statistics."""
from collections import Counter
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
dest = base / 'v23/final-dependency-reconcile' / utc().replace(':', '')
progress('PRE-STEP v23/final dependency inventory: authority=D-0/5b/W.6; '
    'duplicate check=frozen owner bindings and original submission/collection receipts; '
    'account=none/GPU=0. Light metadata only; no score, bootstrap, job or download.')
binding_path = base / 'v23/frozen-pareto-score-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(binding_path)]) == binding_path.read_bytes()
binding = read(binding_path)
catalog = [(p.parent, read(p)) for p in jobs.glob('blend-score-*/inputs.json')]
owners = []
for bound in binding['jobs']:
    original = read(Path(bound['folder']) / 'inputs.json')
    identity = (original['scorer_kind'], original['render_owner'])
    submitted, prepared = [], []
    for folder, inp in catalog:
        if (inp.get('scorer_kind'), inp.get('render_owner')) != identity:
            continue
        if (folder / 'submission.json').exists():
            status_path, receipt_path = folder / 'latest-status.json', folder / 'summary-collection.json'
            submitted.append(dict(folder=str(folder), identity=read(folder / 'submission.json'),
                status=read(status_path) if status_path.exists() else None,
                collection=read(receipt_path)['status'] if receipt_path.exists() else None,
                collection_sha256=sha(receipt_path) if receipt_path.exists() else None))
        elif not (folder / 'submission-intent.json').exists():
            prepared.append(str(folder))
    complete = [r for r in submitted if r['status'] and r['status']['status'] == 'COMPLETE']
    active = [r for r in submitted if not r['status'] or r['status']['status'] in ('RUNNING', 'QUEUED')]
    assert len(complete) <= 1 and len(active) <= 1, identity
    assert not (complete and active), identity
    state = ('DONE' if complete and complete[0]['collection'] == 'COMPLETE' else
             'COLLECT' if complete else 'RUNNING' if active else 'NOT_SUBMITTED')
    owners.append(dict(kind=identity[0], owner=identity[1], account=bound['account'],
        original_folder=bound['folder'], state=state, submitted=submitted, prepared=prepared))
exports = []
for folder in sorted(jobs.glob('blend-plan-*-seals-*-v23')):
    if not (folder / 'submission.json').exists():
        continue
    if not ('-pcm16-' in folder.name or folder.name.startswith('blend-plan-pareto-seals-')):
        continue
    receipt = folder / 'summary-collection.json'
    exports.append(dict(folder=str(folder), account=read(folder / 'spec.json')['account'],
        identity=read(folder / 'submission.json'),
        status=read(folder / 'latest-status.json') if (folder / 'latest-status.json').exists() else None,
        collection=read(receipt)['status'] if receipt.exists() else None,
        collection_sha256=sha(receipt) if receipt.exists() else None))
certificate = jobs / 'blend-plan-final-assembly-check-v23/collected-summary/final-pareto-contracts/result.json'
proof = read(certificate)
assert proof['status'] == 'PASS_FINAL_PARETO_ASSEMBLY_CONTRACTS'
assert proof['tests'] == 7 and proof['failures'] == proof['errors'] == 0
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(certificate)]) == certificate.read_bytes()
counts = dict(Counter(row['state'] for row in owners))
record = dict(utc=utc(), status='RECONCILED_FINAL_REPORT_DEPENDENCIES', documents=docs,
    binding=dict(path=str(binding_path), sha256=sha(binding_path)), counts=counts, owners=owners,
    exports=exports, certificate=dict(path=str(certificate), sha256=sha(certificate)),
    remote_poll_performed=False, metric_calls=0, statistical_calls=0, new_jobs=0, audio_bytes=0, gpu_hours=0)
dest.mkdir(parents=True, exist_ok=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/PARETO_REPORT_STATUS.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — final assembly certified; owner inventory\n\n'
        'Original Kaggle final assembly certificate PASS: 7 tests, zero failures/errors. '
        'The certificate binds the unchanged numerical report modules. '
        'Saved original-owner receipt counts: ' + json.dumps(counts, sort_keys=True) + '. '
        'These are ownership counts, not partial quality results or a fresh remote poll. '
        'F0 gates remain independent; final Pareto statistics wait for all original seal exports. '
        'Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/final dependencies reconciled; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile final Pareto dependencies and certificate',
    'Collect original terminal scorers; first-submit only deferred unique owners as sirvesta128 capacity opens. '
    'Prepare each remaining account seal export after its original owners are collected. '
    'Keep polling original F0 gates; bind final Pareto report only on complete certified exports.',
    [dest, 'docs/v23/PARETO_REPORT_STATUS.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), counts=counts,
    unfinished=[dict(owner=o['owner'], kind=o['kind'], account=o['account'], state=o['state'],
        prepared=[p for p in o['prepared'] if 'certified' in p]) for o in owners if o['state'] != 'DONE'],
    exports=len(exports))), flush=True)
