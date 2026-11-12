"""One private Pareto transport submission with exact input and capacity guards."""
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = Path(sys.argv[1])
assert folder.parent == base / 'v20b' and folder.name.startswith('blend-render-')
documents = reenter()
spec = read(folder / 'spec.json')
assert spec['account'] in {'lquangnhtt', 'sirvesta128'} and spec['gpu'] is False and spec['timeout_s'] == 7200
inputs = read(folder / 'inputs.json')
for peer in (base / 'v20b').glob('blend-render-*/inputs.json'):
    if peer.parent == folder:
        continue
    if read(peer).get('render_owner') == inputs['render_owner']:
        assert not peer.with_name('submission-intent.json').exists(), 'Reservation already attempted'
        assert not peer.with_name('submission.json').exists(), 'Reservation already submitted'
if spec['account'] == 'sirvesta128':
    assert folder.name.endswith('-owner-v23')
    assert inputs['metadata_certificate_account'] == 'lquangnhtt'
    assert all(ref.split('/')[0] == spec['account'] for ref in spec['kernels'])
    route = read(base / 'v23/blend-private-owner-binding-v1/receipt.json')
    assert any(job['folder'] == str(folder) and job['reserved_owner'] == inputs['render_owner'] for job in route['jobs'])
else:
    assert inputs['render_owner'] == folder.name
    assert folder.name not in {'blend-render-' + format(i, '02d') + '-v23' for i in range(9, 14)}, 'Use certified private owner route'
for name in ['submission-intent.json', 'submission.json', 'submission-result.json']:
    assert not (folder / name).exists(), 'Preserve existing original submission evidence'
assert not any(r['ref'] == spec['ref'] for r in read(base / 'v20b/kaggle-runs.json')['runs'])
for p in [folder / 'spec.json', folder / 'inputs.json', Path(spec['script'])]:
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
pin = dict(path=str(folder / 'spec.json'), sha256=sha(folder / 'spec.json'))
verified = []
for p in (base / 'v23/parallel-input-access').glob('*/receipt.json'):
    receipt = read(p)
    if receipt.get('status') == 'PRIVATE_PARALLEL_INPUTS_VERIFIED' and receipt.get('spec') == pin:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes()
        verified.append(dict(path=str(p), sha256=sha(p)))
assert verified
active = []
for row in read(base / 'v20b/kaggle-runs.json')['runs']:
    peer = Path(row['folder'])
    if row['account'] != spec['account'] or row.get('gpu') or not (peer / 'submission.json').exists() or (peer / 'rejected-no-job.json').exists():
        continue
    observation = read(peer / 'latest-status.json') if (peer / 'latest-status.json').exists() else {}
    if observation.get('status') in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}:
        continue
    assert observation and (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(observation['utc'])).total_seconds() < 540, 'Refresh active owner status before launch'
    active.append(peer.name)
assert len(active) < 5, 'Preserve occupied CPU slots'
dest = base / 'v23/parallel-first-submissions' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/Pareto first render submission: authority=V change 2/W.6/5b/5e; duplicate check=no intent, identity, result, registry ref or sibling reservation attempt; passing pinned Kaggle contracts and exact private inputs; account=' + spec['account'] + '/CPU/GPU=0, active owners=' + str(active) + '. One SaveKernel only; no metric or endpoint request.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
import kaggle_job
kaggle_job.submit(folder, spec)
result = read(folder / 'submission-result.json')
record = dict(utc=utc(), documents=documents, spec=pin, verified_inputs=verified,
              observed_active=active, status=result['status'], gpu_hours=0,
              result=dict(path=str(folder / 'submission-result.json'), sha256=sha(folder / 'submission-result.json')))
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/Pareto original render submission: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 submit certified reserved Pareto render ' + folder.name,
           'Poll and collect original reserved render reports; retain the six serial blend sources and original F0 collector. Freeze exact global request ownership before parallel scoring.',
           [dest, folder, base / 'v20b/kaggle-runs.json', 'registry/v20-runs.jsonl'])
print(json.dumps(dict(status=record['status'], folder=str(folder))), flush=True)
if record['status'] != 'SUBMITTED_VERIFIED_PRIVATE_CPU':
    raise SystemExit(2)
