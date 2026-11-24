"""Reuse bounded receipt transport; group unsubmitted render shards by input."""
from collections import defaultdict
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
original = base / 'v23/blend-parallel-preparation-v1/reservation.json'
dest = base / 'v23/blend-parallel-render-plan-v2'
assert not dest.exists()
reservation = read(original)
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(original)]) == original.read_bytes()
for job in reservation['render_jobs']:
    assert not (base / 'v20b' / job['name']).exists()
progress('PRE-STEP v23/Pareto bounded collection and shard grouping: authority=V change 2/W.6/5b; duplicate check=no reserved render folder or submission, original prefix and contract job preserved; account=none/GPU=0. Group only metadata by original input owner to reduce setup; preserve v1 reservation and numerical code.')
grouped = defaultdict(list)
for job in reservation['render_jobs']:
    grouped[job['source_kernel_ref']].extend(job['sample_ids'])
jobs = []
for ref in sorted(grouped):
    ids = grouped[ref]
    assert len(ids) % 7 == 0
    for start in range(0, len(ids), 28):
        jobs.append(dict(name='blend-render-' + format(len(jobs)+1, '02d') + '-v23',
                         source_kernel_ref=ref, sample_ids=ids[start:start+28]))
updated = dict(reservation, render_jobs=jobs, previous_reservation=dict(path=str(original), sha256=sha(original)),
               correction='Group whole sources by original baseline owner; no render was submitted under v1.')
assert {s for j in jobs for s in j['sample_ids']} == {s for j in reservation['render_jobs'] for s in j['sample_ids']}
dest.mkdir(parents=True)
(dest / 'reservation.json').write_text(json.dumps(updated, indent=2) + '\n')
source = Path('.qa/v21/scripts/collect_f0_reports_v23.py').read_text()
source = source.replace("choices=['render', 'score', 'certificate', 'audit']", "choices=['blend-certificate', 'blend-render']")
source = source.replace("if args.kind == 'render':", """if args.kind == 'blend-certificate':
    wanted = {'offline-bootstrap/result.json', 'blend-parallel-contracts/result.json', 'blend-parallel-contracts/tests.log'}
    required_complete = wanted
elif args.kind == 'blend-render':
    wanted = {'offline-bootstrap/result.json', 'blend-parallel-render/result.json',
              'blend-parallel-render/run-lock.json', 'blend-parallel-render/failure.json'}
    wanted |= {'blend-parallel-render/' + row['id'] + '/' + name for row in inputs['rows']
               for name in ('result.json', 'render-intent.json')}
    required_complete = wanted - {'blend-parallel-render/failure.json'}
elif args.kind == 'render':""", 1)
anchor = "        if args.kind == 'render' and status == 'COMPLETE':"
assert source.count(anchor) == 1
source = source.replace(anchor, """        if args.kind == 'blend-certificate' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'blend-parallel-contracts/result.json')
            assert value['status'] == 'PASS_BLEND_PARALLEL_CONTRACTS'
            assert value['tests'] == 10 and value['failures'] == value['errors'] == 0
            assert value['parallel_source_hashes'] == inputs['parallel_source_hashes']
            assert value['original_source_hashes'] == inputs['source_hashes']
            assert value['metric_calls'] == value['model_calls'] == value['gpu_hours'] == 0
            record['verified_result_status'] = value['status']
        elif args.kind == 'blend-render' and status == 'COMPLETE':
            assert required_complete <= set(urls)
            value = read(output / 'blend-parallel-render/result.json')
            assert value['status'] == 'COMPLETE_UNSCORED_BLEND_RENDER'
            assert value['owner'] == inputs['render_owner'] and value['reservation'] == inputs['render_reservation']
            assert value['manifest'] == inputs['manifest']
            assert value['metric_calls'] == value['endpoint_render_calls'] == value['model_calls'] == value['gpu_hours'] == 0
            assert {r['sample_id'] for r in value['rows']} == {r['id'] for r in inputs['rows']}
            assert value['samples'] == len(inputs['rows'])
            for row in value['rows']:
                assert row == read(output / 'blend-parallel-render' / row['sample_id'] / 'result.json')
            record.update(verified_result_status=value['status'], samples=value['samples'], sources=value['sources'])
        elif args.kind == 'render' and status == 'COMPLETE':""")
source = source.replace('Continue original blend owners; F1/F2 remain gated.',
                        'Preserve six serial blend owners; only render the reserved suffix after contracts pass. Freeze exact request ownership before parallel scoring. F1/F2 remain gated.')
collector = Path('.qa/v21/scripts/collect_parallel_reports_v23.py')
assert not collector.exists()
collector.write_text(source)
subprocess.run(['python3', '-m', 'py_compile', str(collector)], check=True)
shutil.copyfile(collector, dest / collector.name)
shutil.copyfile(__file__, dest / Path(__file__).name)
record = dict(utc=utc(), documents=documents, status='GROUPED_UNSUBMITTED_SUFFIX_BY_INPUT',
              previous=dict(path=str(original), sha256=sha(original)), reservation=dict(path=str(dest/'reservation.json'), sha256=sha(dest/'reservation.json')),
              render_jobs=len(jobs), sources=reservation['sources'], samples=reservation['samples'],
              maximum_sources_per_job=4, maximum_output_bytes=2_000_000_000, metric_calls=0, new_jobs=0, local_tests=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
doc = Path('docs/v23/BLEND_EXECUTION_PARALLEL.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — input grouping before first render\n\n'
        'The same untouched suffix now uses ' + str(len(jobs)) + ' render jobs grouped by their original baseline owner, '
        'with at most four whole sources each. This supersedes only the unsubmitted shard layout; v1 evidence is preserved. '
        'The contract job and numerical code are unchanged. Active reservation: `' + str(dest / 'reservation.json') + '`.\n')
progress('RESULT v23/render grouping: jobs=' + str(len(jobs)) + ', unchanged sources=' + str(reservation['sources']) + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 group untouched Pareto renders by original input owner',
           'Collect the single parallel contract job; if it passes, bind v2 render shards and verify private inputs. Preserve active F0 collection and all original serial owners; no parallel metrics before request-plan freeze.', [dest, doc])
print(json.dumps(dict(status=record['status'], render_jobs=len(jobs), reservation=str(dest/'reservation.json'))), flush=True)
