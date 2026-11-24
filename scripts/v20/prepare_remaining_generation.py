"""Exclude all sealed pilot renders; budget complete remaining source shards."""
import copy
from pathlib import Path
from pack_job import BASE, pack
from prepare_phase_b_jobs import read, sha

pilot = BASE/'generation-pilot'
result = read(pilot/'collected/generated/result.json')
assert result['status'] == 'COMPLETE' and result['completed'] == 70
done = {r['id'] for r in result['rows']}
files = {p:'scripts/v20/'+p for p in ('generation_worker.py','kaggle_runtime.py')}
files.update({p:'vendor/sonicmaster/'+p for p in ('model.py','utils.py','configs/tangoflux_config.yaml')})
total = 0
for i, account in enumerate(('aajayagh','lquangnhtt'), 1):
    folder = BASE/('inputs-'+str(i)+'-headerfix')
    ready = read(folder/'collected/prepared-audio/result.json')
    assert ready['status'] == 'COMPLETE' and ready['completed'] == 518
    rows = [r for r in read(folder/'inputs.json')['rows'] if r['id'] not in done]
    assert not done.intersection(r['id'] for r in rows)
    counts = {}
    for row in rows: counts[row['source_id']] = counts.get(row['source_id'], 0)+1
    assert set(counts.values()) == {7}
    assert all(r['role'].startswith('dev-') for r in rows[:sum(r['role'].startswith('dev-') for r in rows)])
    spec = copy.deepcopy(read(pilot/'inputs.json'))
    spec.update(rows=rows, worker_timeout_s=6300,
        input_receipt_sha256=sha(folder/'collected/prepared-audio/result.json'),
        reused_pilot_ids=sorted(done), pilot_receipt_sha256=sha(pilot/'collected/generated/result.json'))
    spec.pop('g1_sources', None)
    print(pack('generation-remaining-'+str(i), account, files,
        'from kaggle_runtime import configure\nconfigure()\nfrom generation_worker import main\nmain(bundle["spec"])',
        spec, gpu=True, timeout=6600,
        datasets=[account+('/sonicmaster-private-vae-f21265c1' if i == 1 else '/sc203-frozen-assets-20261106')],
        kernels=[read(folder/'submission.json')['ref'].removeprefix('/code/')]))
    total += len(rows)
assert total == 966
