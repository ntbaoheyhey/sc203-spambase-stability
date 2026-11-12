"""Prepare one account only after every frozen scorer it owns is collected."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack

parser = argparse.ArgumentParser()
parser.add_argument('account',choices=('aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique',
    'vientaifjs','tietietie','cementtttt','tnpham1710'))
args = parser.parse_args()
docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base/'v20b'
folder_name = 'blend-plan-pareto-seals-'+args.account+'-v23'
dest = base/'v23/pareto-original-seal-exports-v1'/args.account
assert not dest.exists() and not (jobs/folder_name).exists()

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(),path
    return dict(path=str(path),sha256=sha(path))

binding = pin(base/'v23/frozen-pareto-score-binding-v1/receipt.json')
parents = [row for row in read(binding['path'])['jobs'] if row['account'] == args.account]
assert parents
catalog = [(p.parent,read(p)) for p in jobs.glob('blend-score-*/inputs.json')]
groups, input_pins = [], [binding]
for parent in parents:
    original = read(Path(parent['folder'])/'inputs.json')
    matches = []
    for folder, inp in catalog:
        if (inp.get('scorer_kind'),inp.get('render_owner')) != (original['scorer_kind'],original['render_owner']):
            continue
        if not (folder/'submission.json').exists() or not (folder/'latest-status.json').exists():
            continue
        if read(folder/'latest-status.json')['status'] != 'COMPLETE':
            continue
        assert (folder/'summary-collection.json').exists(), 'Collect original complete owner first: '+folder.name
        assert read(folder/'summary-collection.json')['status'] == 'COMPLETE'
        matches.append((folder,inp))
    assert len(matches) == 1, 'Incomplete or ambiguous original owner: '+str(parent['folder'])
    folder, inp = matches[0]
    identity = read(pin(folder/'submission.json')['path'])
    ref = identity['ref'].removeprefix('/code/')
    assert ref.split('/')[0] == args.account and identity['version'] == 1
    for name in ('inputs.json','spec.json','summary-collection.json'):
        input_pins.append(pin(folder/name))
    kind = original['scorer_kind']
    root = 'blend-parallel-scored' if kind == 'blend' else 'f0-supplemental-pq'
    result = pin(folder/'collected-summary'/root/'result.json')
    report = read(result['path'])
    field = 'request_plan' if kind == 'blend' else 'pq_plan'
    assert report['owner'] == inp['render_owner'] == original['render_owner']
    assert report[field] == inp[field]
    groups.append(dict(ref=ref,owner=inp['render_owner'],kind=kind,result=result,
                       original_folder=str(folder),plan=inp[field]))
certificate = pin(jobs/'blend-plan-pcm16-check-v23/collected/pcm16-report-contracts/result.json')
proof = read(certificate['path'])
assert proof['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and proof['tests'] == 20
assert proof['errors'] == proof['failures'] == 0
template = read(pin(jobs/'blend-plan-pcm16-check-v23/inputs.json')['path'])
compact = jobs/'blend-plan-compact-v23'
compact_identity = read(pin(compact/'submission.json')['path'])
compact_result = pin(compact/'collected-summary/compact-plan-result.json')
assert read(compact_result['path'])['status'] == 'VERIFIED_BYTE_IDENTICAL_COMPACT_PLAN'
plans = {}
for item in read(compact_result['path'])['files']:
    original_pin = pin(jobs/'blend-plan-joint-r2-v23/collected-summary/joint-request-plan'/item['name'])
    assert original_pin['sha256'] == item['sha256']
    plans[item['name']] = original_pin
for group in groups:
    name = 'request-plan.json' if group['kind'] == 'blend' else 'f0-pq-plan.json'
    assert group['plan'] == plans[name]
progress('PRE-STEP v23/finished original Pareto seal exports: authority=V change2/W.6/5b; '
    'duplicate check=frozen owner map, exactly one COMPLETE collected descendant per owner, absent export; '
    'account='+args.account+'/CPU/GPU=0. Bind certified audit/transport only, no new metrics or statistics.')
dest.mkdir(parents=True)
files = {}
prior = base/'v23/pcm16-report-contracts-v1/package'
for target in ('offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json',
    'sonic_panel/pareto_seal_export.py','sonic_panel/pareto_seal_report.py',
    'sonic_panel/pareto_report_inputs.py','sonic_panel/blend_request_plan.py','sonic_panel/blend_frontier.py'):
    assert sha(prior/target) == proof['source_hashes'][target]
    output = dest/'package'/target
    output.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(prior/target,output)
    files[target] = str(output)
worker = Path('.qa/v21/scripts/pareto_original_seal_export_worker_v23.py')
output = dest/'package'/worker.name
shutil.copyfile(worker,output)
files[worker.name] = str(output)
source_hashes = {name:sha(path) for name,path in files.items()}
files[certificate['path']] = certificate['path']
spec = dict(account=args.account,gpu=False,certificate=certificate,groups=groups,plans=plans,
    plan_ref=compact_identity['ref'].removeprefix('/code/'),source_hashes=source_hashes,
    wheel_dataset=template['wheel_dataset'],offline_bootstrap=dict(template['offline_bootstrap'],account=args.account))
folder = pack(folder_name,args.account,files,
    'from pareto_original_seal_export_worker_v23 import main\nmain(bundle["spec"])',spec,
    timeout=3600,datasets=[spec['wheel_dataset']],kernels=[spec['plan_ref'],*[g['ref'] for g in groups]])
meta = read(folder/'spec.json')
meta.update(ref=args.account+'/sc203-v23-pareto-seals',title='SC203 v23 Pareto original seals')
(folder/'spec.json').write_text(json.dumps(meta,indent=2)+'\n')
assert Path(meta['script']).stat().st_size < 1_000_000
record = dict(utc=utc(),status='PREPARED_COMPLETE_ACCOUNT_PARETO_SEAL_EXPORT',documents=docs,
    folder=str(folder),account=args.account,owners=len(groups),certificate=certificate,
    input_pins=input_pins,compact_result=compact_result,source_hashes=source_hashes,
    metric_calls=0,statistical_calls=0,local_tests=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
shutil.copyfile(worker,dest/worker.name)
progress('RESULT v23/complete-account Pareto seal export prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 prepare complete original Pareto seal export '+args.account,
    'Verify exact private inputs and submit this unique metadata transport when CPU capacity permits. Preserve F0 gates and all metric owners; final Pareto bootstrap waits for complete verified seal union.',
    [folder,dest/'receipt.json',dest/Path(__file__).name,dest/worker.name])
print(json.dumps(dict(folder=str(folder),owners=len(groups),account=args.account)),flush=True)
