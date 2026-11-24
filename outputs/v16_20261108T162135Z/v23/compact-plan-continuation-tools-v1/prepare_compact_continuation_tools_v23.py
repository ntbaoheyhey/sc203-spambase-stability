"""Prepare metadata-only collection for the unique compact plan transport."""
from pathlib import Path
import json
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, reenter, sha, utc

docs = reenter()
dest = Path('outputs/v16_20261108T162135Z/v23/compact-plan-continuation-tools-v1')
assert not dest.exists()
progress('PRE-STEP v23/compact plan continuation tools: authority=W.6/5b/fix-1; duplicate check=unique original compact transport, no new remote or scientific operation; account=none/GPU=0. Prepare selected JSON validation and bounded original diagnostic logs; preserve existing collectors and all immutable evidence.')
dest.mkdir()
original = Path('.qa/v21/scripts/collect_direct_probe_v23.py')
source = original.read_text()
source = source.replace("choices=['mount-probe', 'report-certificate', 'blend-score', 'supplemental-pq']", "choices=['compact-plan']")
before = "if args.kind == 'mount-probe':"
after = """if args.kind == 'compact-plan':
    assert folder.name == 'blend-plan-compact-v23'
    wanted = {'compact-plan-result.json'} | {'joint-request-plan/' + p['name'] for p in inputs['pins']}
    required_complete = wanted
elif args.kind == 'mount-probe':"""
assert source.count(before) == 1
source = source.replace(before, after)
marker = "        if args.kind == 'mount-probe' and status == 'COMPLETE':"
replacement = """        if args.kind == 'compact-plan' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'compact-plan-result.json')
            assert value['status'] == 'VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
            assert value['original_ref'] == inputs['original_ref'] and value['original_version'] == inputs['original_version']
            assert value['files'] == inputs['pins'] and value['source_hashes'] == inputs['source_hashes']
            assert value['original_request_ownership_unchanged'] is True
            assert all(value[k] == 0 for k in ('metric_calls', 'statistical_calls', 'model_calls', 'audio_calls', 'gpu_hours'))
            for item in inputs['pins']:
                target = output / 'joint-request-plan' / item['name']
                assert target.stat().st_size == item['bytes'] and sha(target) == item['sha256']
            record['verified_result_status'] = value['status']
        elif args.kind == 'mount-probe' and status == 'COMPLETE':"""
assert source.count(marker) == 1
source = source.replace(marker, replacement)
collector = Path('.qa/v21/scripts/collect_compact_plan_v23.py')
assert not collector.exists()
collector.write_text(source)
observer = Path('.qa/v21/scripts/observe_pareto_transport_logs_v23.py')
assert not observer.exists()
old_observer = Path('.qa/v21/scripts/observe_final_gate_logs_v23.py')
source = old_observer.read_text()
before = "assert ('-f0-score-' in name or '-f0-gate-' in name) and name.endswith('-v23') and '/' not in name"
after = "assert name in ('blend-plan-mount-direct-r1-v23', 'blend-plan-compact-v23')"
assert source.count(before) == 1
source = source.replace(before, after).replace('original F0 scorer logs', 'original Pareto transport logs')
observer.write_text(source)
for path in (collector, observer, Path(__file__)):
    shutil.copyfile(path, dest/path.name)
record = dict(utc=utc(), documents=docs, status='PREPARED_METADATA_ONLY_TRANSPORT_TOOLS',
              source_hashes={p.name:sha(p) for p in (collector, observer)},
              new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
progress('RESULT v23/compact continuation tools prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare compact plan collector and observer',
           'Read bounded original mount/compact logs, collect only terminal JSON, then bind a single scoped pre-metric recovery after both certificates pass. Preserve original F0 gate jobs.', [dest])
