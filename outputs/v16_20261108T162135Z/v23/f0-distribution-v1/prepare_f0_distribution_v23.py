"""Reconcile original access probes and prepare private checkpoint grants."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-distribution-v1'
assert not dest.exists()
allowed = ['aajayagh', 'mnhcutephoomaique', 'sirvesta128', 'vientaifjs',
           'tietietie', 'cementtttt', 'tnpham1710']
progress('PRE-STEP v23/F0 distribution: authority=W.6 and recorded private SC203 sharing; '
         'duplicate check=original access transports and final CPU owner identities; '
         'account=none/quota=0 GPU. Diagnose unshared checkpoint kernels, retain failed '
         'read transports, and prepare private viewer grants; no job, model or metric.')
dest.mkdir(parents=True)
originals = []
for arm in ('dft', 'fgd'):
    folder = base / 'v20b' / (arm + '-f0-cpu-r1-v22')
    for name in ('spec.json', 'submission.json'):
        path = folder / name
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    identity = read(folder / 'submission.json')
    assert identity['version'] == 1
    originals.append(identity['ref'].removeprefix('/code/'))
plan = dict(jobs=[dict(account=a, source_refs=originals) for a in allowed],
            private_only=True, preserve_original_versions=True, public_resources=False)
(dest / 'checkpoint-access-plan.json').write_text(json.dumps(plan, indent=2) + '\n')
probes = []
for folder in sorted((base / 'v23/f0-recipient-probes').iterdir()):
    if (folder / 'receipt.json').exists():
        continue
    transports = sorted((folder / 'transport').glob('http-*.json'),
                        key=lambda p: int(p.stem.split('-')[-1]))
    if not transports:
        continue
    last = read(transports[-1])
    assert last['account'] in allowed
    probes.append(dict(folder=str(folder), last_transport=dict(path=str(transports[-1]),
                  sha256=sha(transports[-1])), status=last['http_status']))
source = Path('.qa/v21/scripts/probe_f0_distribution_v23.py').read_text()
source = source.replace("            row = dict(ref=ref)",
                        "            row = dict(ref=ref)\n            record['active_dependency'] = ref\n            session.operation = 'v23_private_dependency_' + ref")
source = source.replace("except Exception as exc:\n    record.update(status='RECIPIENT_PROBE_PARKED'",
                        "except BaseException as exc:\n    record.update(status='RECIPIENT_PROBE_PARKED'")
script = Path('.qa/v21/scripts/probe_f0_distribution_r1_v23.py')
assert not script.exists()
script.write_text(source)
subprocess.run(['python3', '-m', 'py_compile', str(script)], check=True)
shutil.copyfile(script, dest / script.name)
receipt = dict(utc=utc(), documents=docs, original_cpu_kernels=originals, recipients=allowed,
               preserved_probes=probes, diagnosis='Read transport stops on HTTP403; the prior helper '
               'caught Exception but RemoteStop derives from BaseException, so no summary was written. '
               'No remote job was launched or permission changed. Grant existing private checkpoint '
               'access before a fresh recipient verification.', new_jobs=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as f:
    f.write('\n## ' + receipt['utc'] + ' — F0 recipient checkpoint access\n\n'
            '- Item: three recipients reached HTTP403 on an original private dependency; original '
            'probe transports retained. Local exception handling omitted a summary, now repaired.\n'
            '- Evidence: `' + str(dest / 'receipt.json') + '`.\n'
            '- Next: preserve owners/versions, grant approved private viewers to the two final CPU '
            'checkpoint notebooks, then verify recipients; no duplicate scientific jobs.\n'
            '- User decision: none within existing private SC203 sharing authority.\n')
progress('RESULT v23/F0 distribution plan prepared; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 prepare private final checkpoint distribution',
           'Grant the two original private final CPU checkpoint notebooks to approved recipients, '
           'then verify dependencies before assigning unique unsubmitted render partitions. '
           'Collect original FGD final metadata; preserve running first DFT render.',
           [dest, blocked, *[p['folder'] for p in probes]])
print(json.dumps(dict(plan=str(dest / 'checkpoint-access-plan.json'), probes=len(probes))))
