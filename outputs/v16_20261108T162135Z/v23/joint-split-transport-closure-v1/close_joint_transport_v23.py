"""Verify original remote fragment receipts; no payload processing or metrics."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/joint-split-transport-closure-v1'
assert not dest.exists()
progress('PRE-STEP v23/close original JSON fragment transport: authority=W.6/5b/5e; duplicate check=three distinct original submissions and complete collections, no r2 planner intent; account=lquangnhtt/CPU/GPU=0. Check metadata and hashes only; preserve byte-identical scientific payload and all sealed values.')
plan_path = base / 'v23/joint-split-transport-v1/receipt.json'
plan = read(plan_path)
pins = {str(plan_path): sha(plan_path)}
rows = []
for part in plan['parts']:
    folder = Path(part['folder'])
    collection = read(folder / 'metadata-collection.json')
    assert collection['status'] == 'COMPLETE'
    for member in collection['files']:
        assert sha(member['path']) == member['sha256']
        assert Path(member['path']).stat().st_size == member['bytes']
    result_path = folder / 'collected/joint-payload/result.json'
    result = read(result_path)
    assert result['status'] == 'COMPLETE_ORIGINAL_JSON_TRANSPORT_FRAGMENT'
    assert all(result[k] == part[k] for k in ('index', 'count', 'file_name', 'bytes', 'sha256', 'payload_sha256', 'compressed_sha256'))
    assert result['metric_calls'] == result['model_calls'] == result['training_steps'] == result['gpu_hours'] == 0
    for path in (result_path, folder / 'submission.json', folder / 'metadata-collection.json'):
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
        pins[str(path)] = sha(path)
    rows.append(dict(folder=str(folder), result_sha256=sha(result_path), fragment_sha256=part['sha256']))
assert not (Path(plan['planner']) / 'submission-intent.json').exists()
dest.mkdir(parents=True)
record = dict(utc=utc(), status='PASS_THREE_ORIGINAL_TRANSPORT_FRAGMENTS', documents=docs,
              pins=pins, parts=rows, planner=plan['planner'], payload_sha256=plan['payload_sha256'],
              mac_audio_bytes=0, metric_calls=0, model_calls=0, new_jobs=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
for name in ('close_joint_transport_v23.py', 'prepare_joint_collector_v23.py', 'collect_joint_plan_v23.py'):
    shutil.copyfile(Path('.qa/v21/scripts') / name, dest / name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — bounded JSON transport completed\n\n'
        '| Item | State | Evidence / next action |\n|---|---|---|\n'
        '| Phase R, W.1 replay, W.2 cache, W.3 research/contracts/profile | DONE | Prior immutable receipts retained. |\n'
        '| Matched F0 CPU training and 38 scorer collections | DONE | Original 77-step pair; 64 train-dev sources per arm. |\n'
        '| F0 gate analysis | IN PROGRESS | Original sirvesta128 owners last read RUNNING; no duplicate. |\n'
        '| Six original serial blend owners and 17 render collections | DONE | Reuse original waveforms and seals. |\n'
        '| Joint JSON transport fragments | DONE | All three original private jobs COMPLETE and receipts verified. |\n'
        '| Joint request ownership plan | IN PROGRESS | r2 payload unchanged; verify private fragments, submit once. |\n'
        '| Remaining blend/PQ scoring and Pareto report | NOT STARTED | Requires committed joint freeze. |\n'
        '| F1/G-F1 and F2 | NOT STARTED | Independent F0 gates still apply. |\n\n'
        'Evidence: `' + str(dest / 'receipt.json') + '`. The source-size limit is an infrastructure issue; no numerical code, input JSON, gate, runtime or existing metric was changed.\n')
progress('RESULT v23/original fragment transport COMPLETE; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 verify all original metadata transport fragments',
           'Verify private inputs and submit blend-plan-joint-r2-v23 once; poll original F0 gates and collect only terminal reports. No new metrics until joint freeze is committed.', [dest, doc])
print(json.dumps(dict(status=record['status'], planner=record['planner'])), flush=True)
