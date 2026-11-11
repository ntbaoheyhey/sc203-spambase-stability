"""Prepare existing private dependency grants and two runtime-only bootstraps."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack, BASE

reenter()
dest = BASE.parent / 'v23/shared-f0-inputs-v1'
assert not dest.exists()
allowed = ['aajayagh','lquangnhtt','mnhcutephoomaique','sirvesta128',
           'vientaifjs','tietietie','cementtttt','tnpham1710']
bindings = [read(BASE.parent / ('v23/' + arm + '-final-render-binding-v1/receipt.json'))
            for arm in ('dft','fgd')]
specs = [read(Path(j['folder']) / 'spec.json') for b in bindings for j in b['jobs']]
refs = sorted({r for s in specs for r in s['kernels']
               if '-f0-cpu-r1-' not in r})
assert all(r.split('/')[0] in allowed for r in refs)
progress('PRE-STEP v23/F0 private input distribution: authority=W.6 and recorded private '
         'SC203 sharing; duplicate check=existing immutable source notebooks, original recipient '
         'HTTP403 receipts and absent new bootstrap identities; account=none/GPU=0. Prepare '
         'private read grants only, retaining all owners, versions, bindings and source bytes.')
dest.mkdir(parents=True)
plan = dict(jobs=[dict(account=a, source_refs=[r for r in refs if not r.startswith(a + '/')])
                  for a in allowed], private_only=True, preserve_original_versions=True)
(dest / 'access-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
native = read(BASE / 'dft-f0-render-01-v23/inputs.json')
package = BASE.parent / 'v23/native-dev-io-preparation-v1/package'
files = {n: str(package / n) for n in ('offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json')}
for n, p in files.items():
    assert sha(p) == native['source_hashes'][n]
jobs = []
for account, tag in [('cementtttt','cement'),('tnpham1710','tnpham')]:
    spec = dict(native['offline_bootstrap'], account=account)
    name = 'bootstrap-f0-' + tag + '-v23'
    assert not (BASE / name).exists()
    probes = [p for p in (BASE.parent / 'v23/f0-recipient-probes').glob(account + '-*/receipt.json')]
    probe = sorted(probes)[-1]
    ds = [d for d in read(probe)['datasets'] if d['ref'] == 'lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']
    assert len(ds) == 1 and ds[0]['status'] == 'PRIVATE_METADATA_READ'
    folder = pack(name, account, files, 'from offline_bootstrap_worker import main\nmain(bundle["spec"])',
                  spec, timeout=1800, datasets=[ds[0]['ref']])
    jobs.append(dict(account=account, folder=str(folder), dataset_probe=dict(path=str(probe), sha256=sha(probe))))
receipt = dict(utc=utc(), grant_refs=refs, approved_profiles=allowed, bootstrap_jobs=jobs,
               remote_mutations=0, training=0, scoring=0, gpu_hours=0, data_processed_on_mac=False)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 shared inputs plan prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare private F0 sources and new-profile bootstraps',
           'Apply only missing private source viewers serially, then verify all recipients. '
           'Run the two unique CPU runtime-only bootstraps before new-profile research use; '
           'preserve original DFT/FGD renders and all final weights.',
           [dest, *[j['folder'] for j in jobs]])
print(json.dumps(dict(plan=str(dest / 'access-plan.json'), grants=len(refs), bootstrap_jobs=jobs)))
