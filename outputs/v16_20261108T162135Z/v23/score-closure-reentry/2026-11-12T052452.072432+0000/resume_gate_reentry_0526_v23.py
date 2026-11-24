"""Reconcile existing full-support scorer identities; no scientific computation."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/score-closure-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/D-0 score closure reconciliation: authority=D-0/W.1-W.6/5b/5e; duplicate check=original 38 scorer identities, committed final checkpoints and active inherited collector; account=none/quota=0 GPU. Metadata only; preserve running jobs, original results, grants and amendments.')
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v20b/fgd-f0-cpu-r1-v22/collected-summary/fgd-f0/result.json',
            'v20b/dft-f0-cpu-r1-v22/collected-summary/dft-f0/result.json',
            'v23/f0-gate-owner-local-plan-v2/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
rows = []
for arm, first in [('FGD', 'fgd-f0-score-01-temp-v23'), ('DFT', 'dft-f0-score-01-r1-v23')]:
    sources, samples, common = set(), set(), None
    for index in range(1, 20):
        name = first if index == 1 else arm.lower() + '-f0-score-' + format(index, '02d') + '-v23'
        folder = base / 'v20b' / name
        for filename in ['spec.json', 'inputs.json', 'submission.json']:
            path = folder / filename
            assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        inputs, identity = read(folder / 'inputs.json'), read(folder / 'submission.json')
        assert inputs['arm'] == arm and inputs['partition_index'] == index
        assert identity['version'] == 1 and identity['kernel_id']
        if common is None:
            common = inputs['checkpoint']
        assert common == inputs['checkpoint']
        owned = {r['source_id'] for r in inputs['rows']}
        ids = {r['id'] for r in inputs['rows']}
        assert not sources.intersection(owned) and not samples.intersection(ids)
        assert all(r['official_split'] == 'train' and r['role'] == 'fgd-dev' for r in inputs['rows'])
        sources.update(owned)
        samples.update(ids)
        collection = folder / 'summary-collection.json'
        status = folder / 'latest-status.json'
        rows.append(dict(arm=arm, partition=index, folder=str(folder), identity=identity,
                         identity_sha256=sha(folder / 'submission.json'),
                         status=read(status) if status.exists() else None,
                         collection_sha256=sha(collection) if collection.exists() else None))
    assert len(sources) == 64 and len(samples) == 448
processes = subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True)
controllers = [line.strip().replace(str(Path.home()), '<HOME>') for line in processes.splitlines()
               if 'watch_f0_to_gate_ready_current_v23.py' in line or 'tools/v16_watch.py' in line]
route = base / 'v23/owner-gate-route-readback/2026-11-12T051820.559879+0000/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(route)]) == route.read_bytes()
pins[str(route)] = sha(route)
record = dict(utc=utc(), documents=documents, pins=pins, original_scorers=rows,
              observed_controllers=controllers, original_scorers_submitted=38,
              local_metric_calls=0, local_statistical_calls=0, new_jobs=0, gpu_hours=0,
              free_bytes=shutil.disk_usage('.').free)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — score closure handoff reconciled\n\n'
                 '| Item | State | Evidence / next action |\n|---|---|---|\n'
                 '| D-0, Phase R, W.1 sampler, W.2 mounted dataset | DONE | Original committed hashes reverified in the receipt below. |\n'
                 '| Matched F0 CPU training and all 38 renders | DONE | Original step-77 checkpoints retained; each submitted scorer binds its original render. |\n'
                 '| FGD/DFT scorer submission | DONE | 19 original version-1 identities per arm; each covers 64 train-dev sources / 448 variants without duplicate ownership. |\n'
                 '| Original scorer collection and independent F0 gates | IN PROGRESS | Preserve original identities; collect only missing terminal reports, then audit seals and run unchanged gates on Kaggle. |\n'
                 '| W.3 literature/contracts/cost, validity, fixed baselines | DONE | Prior completed evidence retained; no repeated research, tests or scoring. |\n'
                 '| Blend frontier and operations | IN PROGRESS | Preserve serial original blend owner and watcher. |\n'
                 '| F1, G-F1, V.6 switch, F2 freeze | NOT STARTED | Await independent F0 quality/sanity results. |\n\n'
                 'This corrects the inherited next-action text, which still mentioned submitting renders and collecting training although both were complete. No authorization is re-recorded. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/D-0 score closure: all 38 original scorers submitted; preserve inherited controller and pending owners; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile full F0 score closure after handoff',
           'Preserve active original-score controller 36273 and status watcher. Incoming private gate route verified. Once 19 complete collections exist for an arm, bind and submit its unique Kaggle CPU gate, preserving original checkpoint/Cv seals. Continue original blend chain. F1/F2 remain gated.',
           [dest, doc])
print(json.dumps(dict(status='RECONCILED_EXISTING_F0_SCORERS', receipt=str(dest / 'receipt.json'),
                      collected={arm: sum(bool(r['collection_sha256']) for r in rows if r['arm'] == arm)
                                 for arm in ['FGD', 'DFT']})), flush=True)
