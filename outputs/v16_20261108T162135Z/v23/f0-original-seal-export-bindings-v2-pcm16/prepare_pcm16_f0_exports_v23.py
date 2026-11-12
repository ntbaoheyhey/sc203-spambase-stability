"""Bind owner-local Kaggle transport to the original complete F0 score receipts."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import pack

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/f0-original-seal-export-bindings-v2-pcm16'
assert not dest.exists()
allowed = {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}

def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))

certificate = pin(jobs / 'blend-plan-pcm16-check-v23/collected/pcm16-report-contracts/result.json')
proof = read(certificate['path'])
assert proof['status'] == 'PASS_PCM16_REPORT_CONTRACTS' and proof['tests'] == 20
assert proof['failures'] == proof['errors'] == 0
pin(jobs / 'blend-plan-pcm16-check-v23/metadata-collection.json')
template = read(pin(jobs / 'blend-plan-pcm16-check-v23/inputs.json')['path'])
groups, gates, runtime, manifest, visqol = {}, [], None, None, None
joint = read(pin(jobs/'blend-plan-joint-r2-v23/inputs.json')['path'])
original_renders = {o['result']['sha256']: o['render'] for o in joint['f0_owners']}
for old in (base/'v23/f0-original-seal-export-bindings-v1').glob('receipt.json'):
    for item in read(old)['jobs']:
        assert not (Path(item['folder'])/'submission-intent.json').exists()
for arm in ('FGD','DFT'):
    gate_pin = pin(jobs / (arm.lower()+'-f0-gate-v23') / 'inputs.json')
    gate = read(gate_pin['path'])
    gates.append(gate_pin)
    assert len(gate['score_inputs']) == 19
    for owner in gate['score_inputs']:
        result_pin, audit_pin = owner['expected_pins']['result'], owner['expected_pins']['metric_audit']
        for item in (result_pin, audit_pin):
            assert pin(item['path']) == item
        report = read(result_pin['path'])
        audit = read(audit_pin['path'])
        assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
        assert report['checkpoint_sha256'] == gate['gate']['checkpoint']['sha256']
        folder = Path(result_pin['path']).parents[2]
        collection = read(pin(folder/'summary-collection.json')['path'])
        assert collection['status'] == 'COMPLETE'
        identity = read(pin(folder/'submission.json')['path'])
        assert identity['ref'].removeprefix('/code/') == owner['ref'] and identity['version'] == 1
        account = owner['ref'].split('/')[0]
        assert account in allowed
        if runtime is None:
            runtime = report['metric_binding']
            manifest = gate['gate']['manifest']
            visqol = gate['gate']['visqol']
        assert report['metric_binding'] == runtime and gate['gate']['manifest'] == manifest and gate['gate']['visqol'] == visqol
        groups.setdefault(account, []).append(dict(ref=owner['ref'], arm=arm,
            result=result_pin, metric_audit=audit_pin, checkpoint_sha256=report['checkpoint_sha256'],
            render=pin(original_renders[result_pin['sha256']]['path'])))
assert sum(map(len, groups.values())) == 38 and pin(manifest['path']) == manifest
progress('PRE-STEP v23/F0 exact seal export binding: authority=V change2/W.6/5e; duplicate check=38 original COMPLETE scores and corrected PCM16 certificate, v1 templates never submitted, no new exporter intent, F0 gate jobs untouched; accounts=original score owners/CPU/GPU=0. Source packaging and receipt checks only; actual raw-seal checks run on Kaggle.')
dest.mkdir(parents=True)
package = dest/'package'
files = {}
prior_package = base/'v23/pcm16-report-contracts-v1/package'
for target in ('offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json',
               'sonic_panel/pareto_seal_export.py','sonic_panel/pareto_seal_report.py',
               'sonic_panel/pareto_report_inputs.py','sonic_panel/blend_request_plan.py','sonic_panel/blend_frontier.py'):
    source = prior_package/target
    assert sha(source) == proof['source_hashes'][target]
    output = package/target
    output.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source, output)
    files[target] = str(output)
worker = package/'f0_original_seal_export_worker_v23.py'
shutil.copyfile('.qa/v21/scripts/f0_original_seal_export_worker_v23.py',worker)
files[worker.name] = str(worker)
source_hashes = {target:sha(path) for target,path in files.items()}
files[certificate['path']] = certificate['path']
files[manifest['path']] = manifest['path']
prepared=[]
for index,(account,owned) in enumerate(sorted(groups.items()),1):
    name = 'blend-plan-f0-seals-'+format(index,'02d')+'-pcm16-v23'
    assert not (jobs/name).exists()
    spec = dict(account=account,gpu=False,certificate=certificate,manifest=manifest,
        runtime=runtime,visqol=visqol,groups=owned,source_hashes=source_hashes,
        wheel_dataset=template['wheel_dataset'],
        offline_bootstrap=dict(template['offline_bootstrap'],account=account))
    owned_files = dict(files)
    for item in owned:
        owned_files[item['render']['path']] = item['render']['path']
    folder=pack(name,account,owned_files,'from f0_original_seal_export_worker_v23 import main\nmain(bundle["spec"])',
        spec,timeout=3600,datasets=[spec['wheel_dataset']],kernels=[g['ref'] for g in owned])
    meta=read(folder/'spec.json')
    meta.update(ref=account+'/sc203-v23-pcm16-f0-seals-'+format(index,'02d'), title='SC203 v23 original F0 seals '+format(index,'02d'))
    (folder/'spec.json').write_text(json.dumps(meta,indent=2)+'\n')
    assert Path(meta['script']).stat().st_size < 1_000_000
    prepared.append(dict(folder=str(folder),account=account,original_owners=len(owned),spec_sha256=sha(folder/'spec.json')))
record=dict(utc=utc(),status='PREPARED_ORIGINAL_F0_SEAL_EXPORTS',documents=docs,
    certificate=certificate,gate_inputs=gates,jobs=prepared,source_hashes=source_hashes,
    new_metric_calls=0,statistical_calls=0,gate_calls=0,local_tests=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v23/PARETO_REPORT_STATUS.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — exact original F0 seal exports bound\n\n'
        'The corrected PCM16 transport certificate passed 20/20 Kaggle tests. Eight owner-local CPU '
        'exports are prepared for the 38 completed original F0 score partitions. They read only '
        'oracle cheap/ViSQOL request/result/complete bytes through certified validators; no gate, '
        'score, bootstrap, model or audio operation is included. Each needs private input readback '
        'and a free CPU slot before first submission. Existing gate jobs continue. Evidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT v23/F0 original-seal exporters prepared; evidence='+str(dest/'receipt.json'))
checkpoint('v23 bind compact original F0 seal exports',
    'Verify and first-submit owner-local seal exports within CPU capacity; collect metadata audit and remaining Pareto owners. Preserve both running original F0 gates and unchanged scientific gates.',
    [dest/'receipt.json',dest/Path(__file__).name,worker,'docs/v23/PARETO_REPORT_STATUS.md',*[j['folder'] for j in prepared]])
print(json.dumps(dict(receipt=str(dest/'receipt.json'),jobs=prepared)),flush=True)
