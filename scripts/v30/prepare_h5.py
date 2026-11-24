"""Copy verified TRAIN scalar records into one small, private Kaggle package."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from account_pool import ready_accounts
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').is_file() and not Path('../../STOP').is_file()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    owner = 'hoangan269'; assert owner in ready_accounts()
    roots = Path('outputs/v25/jobs')
    prereg = Path('docs/v30/prereg/H5.md'); worker = Path('scripts/v30/h5_holm_worker.py')
    inputs = {prereg, worker, Path('scripts/v30/prepare_h5.py'), Path('docs/v30/REQUEST_v30.md')}
    families = []
    configurations = [
        ('K1+', 'v26-k1plus-owner-aggregate-r1', 'S_on', 'S_off', 'tail', 'common'),
        ('K2', 'v26-k2-owner-aggregate-r1', 'peak', 'hard', 'whole', 'common'),
        ('K3', 'v26-k3-owner-aggregate-r1', 'Z646', 'B645', 'last3', 'full'),
        ('K5', 'v26-k5-owner-aggregate-r1', 'R10', 'U10', 'whole', 'common'),
        ('K7a', 'v26-k7-owner-aggregate-r1', 'N10', 'L10', 'blend_mean', 'common'),
        ('K7b', 'v26-k7-latent-owner-aggregate-r2', 'L_grid', 'W_grid', 'blend_mean', 'common')]
    for label, job, chosen, baseline, target, support in configurations:
        folder = roots/job; manifest = json.loads((folder/'manifest.json').read_text())
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        result_path = folder/'collected'/manifest['result_path']
        result = json.loads(result_path.read_text()); aggregate = unpack(folder/'run.py')['spec']
        assert any(o['path']==str(result_path) and o['sha256']==sha(result_path) for o in manifest['outputs'])
        assert result['official_split']=='train' and not result['fresh_test_accessed']
        ids = result['source_ids']; all_ids = aggregate['cohort']['source_ids']
        assert ids == (all_ids if label=='K1+' else all_ids[8:])
        if label == 'K1+':
            assert aggregate['primary_arm']==chosen and aggregate['baseline_arm']==baseline
        else:
            assert result['chosen']==chosen and result['baseline']==baseline
        regions = [f'blend_{i:02d}' for i in range(9)] if target=='blend_mean' else [target]
        pins = aggregate['parts_by_support'][support] if 'parts_by_support' in aggregate else aggregate['parts']
        records = []; provenance = []; seen = set()
        for pin in pins:
            score_folder = roots/pin['ref'].split('/sc203-',1)[1]
            score_manifest = json.loads((score_folder/'manifest.json').read_text())
            assert score_manifest['status']=='COMPLETE' and score_manifest['private_verified']
            relative = pin.get('result_path', 'stitch-score/result.json' if label.startswith('K7') else 'paired-score/result.json')
            score_path = score_folder/'collected'/relative
            assert sha(score_path)==pin['sha256']
            assert any(o['path']==str(score_path) and o['sha256']==sha(score_path) for o in score_manifest['outputs'])
            score = json.loads(score_path.read_text()); inputs.add(score_path)
            assert score['evaluator_binding']==result['evaluator_binding']
            for entry in score['files']:
                if not entry['path'].startswith('rows/') or not entry['path'].endswith('.jsonl'):
                    continue
                path = score_path.parent/entry['path']; selected = []
                for line in path.read_text().splitlines():
                    row = json.loads(line)
                    if (row['source_id'] not in ids or row['arm'] not in [chosen,baseline]
                        or row['aligned'] is not False or row['region'] not in regions): continue
                    key = (row['source_id'],row['arm'],row['region'])
                    assert key not in seen; seen.add(key)
                    # Copy numeric fields without performing arithmetic on the Mac.
                    selected.append({k:row[k] for k in ['source_id','arm','aligned','region','start','stop','support','pq','visqol']})
                if selected:
                    assert sha(path)==entry['sha256']
                    assert any(o['path']==str(path) and o['sha256']==sha(path) for o in score_manifest['outputs'])
                    inputs.add(path); records.extend(selected)
                    provenance.append(dict(path=str(path),sha256=sha(path),kernel_ref=pin['ref'],result_sha256=pin['sha256']))
        assert len(seen)==len(ids)*2*len(regions)
        families.append(dict(label=label,source_ids=ids,chosen=chosen,baseline=baseline,
            target=target,support=support,regions=regions,records=records,provenance=provenance,
            aggregate_job=job,aggregate_result_sha256=sha(result_path),
            original_verdict=result['verdict'],original_target=result['primary_scalars']['raw'][target]))
        inputs.update([folder/'run.py', result_path])
    template_path = roots/'v26-k1plus-owner-aggregate-r1/run.py'; template = unpack(template_path)
    files = {n:template['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    files[worker.name] = worker.read_text()
    payload = json.dumps(dict(families=families),sort_keys=True,allow_nan=False)+'\n'
    files['h5-payload.json'] = payload
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    input_paths = sorted({Path(str(p)) for p in inputs})
    for path in input_paths:
        assert not path.is_absolute(), str(path)
        assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(),str(path)
    commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    offline = dict(template['spec']['offline_bootstrap'],account=owner)
    spec = dict(prereg_sha256=sha(prereg),payload_sha256=hashlib.sha256(payload.encode()).hexdigest(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},offline_bootstrap=offline)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code = ('import base64,json,zlib,sys\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from h5_holm_worker import main\n    main(b["spec"])\n')
    ast.parse(code); assert len(code.encode())<1_000_000
    job = 'v30-h5-holm-r1'; ref = owner+'/sc203-'+job; folder=roots/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    meta = dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=[])
    manifest = dict(account=owner,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in input_paths],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        source_ids=[],result_path='h5-holm/result.json',collect_roots=['h5-holm','runtime-lock.json'],
        study='H5',phase='secondary_analysis',v30_authority=str(prereg),prereg_sha256=sha(prereg),
        new_test_compute=False,data_scope='existing_k_train_scalar_receipts',model_calls=0,metric_calls=0)
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,account=owner,source_files=len(input_paths),script_bytes=len(code.encode()),submitted=False)))


if __name__=='__main__':main()
