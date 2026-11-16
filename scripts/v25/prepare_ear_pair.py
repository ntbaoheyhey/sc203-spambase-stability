"""Package the locked TRAIN validation; no audio or metric calls on the Mac."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack
from ear_adoption import review_ear


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(job, relative):
    job = resolve_job(job)
    folder = Path('outputs/v25/jobs')/job
    path = folder/'collected'/relative
    m = json.loads((folder/'manifest.json').read_text())
    assert m['status'] == 'COMPLETE'
    assert any(o['path'] == str(path) and o['sha256'] == sha(path) for o in m['outputs'])
    return path, m, json.loads(path.read_text())


def resolve_job(job):
    """Follow only explicit, identity-preserving pre-submission migrations."""
    seen = set()
    while True:
        assert job not in seen, 'Cyclic job migration'
        seen.add(job)
        path = Path('outputs/v25/jobs')/job/'manifest.json'
        if not path.exists():
            return job
        row = json.loads(path.read_text())
        target = row.get('superseded_by')
        if not target:
            if row['status'] in ['ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'] and row.get('phase')=='validation':
                from full40_result import resolve_full40_result, verified_json
                proof_folder=Path('outputs/v25/jobs/ear-pair-full40-result-tests-r1')
                proof_manifest=proof_folder/'manifest.json'
                if proof_manifest.exists() and json.loads(proof_manifest.read_text())['status']=='COMPLETE':
                    proof,pm=verified_json(proof_folder,'full40-result-tests/result.json')
                    assert proof['all_pass'] and proof['tests']==9
                    assert pm['source_hashes']['full40_result.py']==sha('scripts/v25/full40_result.py')
                    return resolve_full40_result(job)
            return job
        assert row['status'] == 'SUPERSEDED_PRE_SUBMIT' and not row.get('start_utc')
        other = json.loads((path.parent.parent/target/'manifest.json').read_text())
        assert other['migration']['origin_job'] == job
        assert other['source_hashes'] == row['source_hashes']
        assert other.get('source_ids') == row.get('source_ids')
        if row.get('phase')=='part':
            before=unpack(path.parent/'run.py')['spec'];after=unpack(path.parent.parent/target/'run.py')['spec']
            for key in ['entries','w1_sha256','sample_sha256','repeats_sha256','metric_pins','metric_sources','visqol','metric_cache_manifest_sha256']:
                assert before[key]==after[key]
        job = target


def measurement_hashes(result_path, manifest):
    """An aggregate validates retained scores; its origin owns measurement code."""
    if manifest.get('phase')!='full40_aggregate':
        return manifest['source_hashes']
    origin_job=manifest['resume_origin']
    assert resolve_job(origin_job)==Path(result_path).parents[2].name
    folder=Path('outputs/v25/jobs')/origin_job
    original=json.loads((folder/'manifest.json').read_text())
    assert sha(folder/'run.py')==original['script_sha256']
    bundle=unpack(folder/'run.py')
    for name,source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest()==original['source_hashes'][name]
    return original['source_hashes']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('code', choices=[f'E{i}' for i in range(1,10)])
    parser.add_argument('--cohort-kind',choices=['vocal','no_vocal'],default='vocal')
    parser.add_argument('--account',choices=['lquangnhtt','sirvesta128','cementtttt'],default='lquangnhtt')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assets_job='t5-assets-r2' if args.cohort_kind=='vocal' else 't5-novocal-assets-r1'
    assets, parent, result = verified(assets_job, 't5-assets/result.json')
    models, _, wheels = verified('machine-assets-r1', 'machine-assets/result.json')
    pilot, _, tested = verified('t5-focus-e1-pilot-r1', 'focused-detector/result.json')
    assert tested['n_sources'] == 4
    cohort = Path('outputs/v25/cohorts/t5_train40.json' if args.cohort_kind=='vocal' else 'outputs/v25/cohorts/t5_no_vocal40.json')
    protocol = Path('docs/v25/MACHINE_LISTENING_PROTOCOL_v2.md')
    note = Path('docs/v25/learn/EARS_V2.md')
    assert result['cohort_sha256'] == sha(cohort)
    receipt = json.loads(Path('outputs/v25/provenance/machine_wheels_lquangnhtt.json').read_text())
    assert receipt['private_verified'] and receipt['archive_sha256'] == wheels['wheel_archive_sha256']
    prior = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    scoring = unpack(Path('outputs/v25/jobs/w3-score-p0-r1/run.py'))
    files = {n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    paths = {'ear_pair_worker.py':'scripts/v25/ear_pair_worker.py',
        'ear_transport.py':'src/v25/toolkit/ear_transport.py',
        'artifact_features.py':'src/v25/toolkit/artifact_features.py',
        'detectors.py':'src/v25/toolkit/detectors.py', 'align.py':'src/v25/toolkit/align.py',
        'injections.py':'src/v25/toolkit/injections.py', 'ear_validation.py':'src/v25/toolkit/ear_validation.py',
        'runlog.py':'src/v25/engine/runlog.py', 'test_ear_validation.py':'tests/v25/test_ear_validation.py'}
    files.update({n:Path(p).read_text() for n,p in paths.items()})
    for name, value in files.items():
        if name.endswith('.py'):
            ast.parse(value, filename=name)
    extra_inputs=[]
    if args.cohort_kind=='no_vocal':
        assert args.code!='E1','Vocal-only code cannot be transported to no-vocal'
        vp,vm,vr=verified('ear-pair-'+args.code.lower()+'-v2-r1','ear-pair/result.json')
        assert vr['n_sources']==40 and vr['pair_eligible']
        validation,_,ears=verified('ear-pair-'+args.code.lower()+'-v2-r1','ear-pair/validation.json')
        guard,gm,gr=verified('dispatch-io-tests-r2','dispatch-io-tests/result.json')
        assert gr['all_pass'] and gm['source_hashes']['ear_adoption.py']==sha('scripts/v25/ear_adoption.py')
        assert vr['official_split']=='train' and not vr['fresh_test_accessed']
        assert vr.get('cohort_kind','vocal')=='vocal'
        assert all(review_ear(ears[n],args.code)['accepted'] for n in ['primary_DSP','ViSQOL_shared_headroom']), \
            'No-vocal validation requires both vocal ears to pass all v25k gates'
        extra_inputs.extend([vp,validation,guard])
        assert all(measurement_hashes(vp,vm)[n]==hashlib.sha256(files[n].encode()).hexdigest()
                   for n in ['artifact_features.py','detectors.py','ear_transport.py','ear_validation.py','injections.py'])
    job = 'ear-pair-'+args.code.lower()+('-novocal' if args.cohort_kind=='no_vocal' else '')+'-v2-r1'
    account = args.account; ref = account+'/sc203-v25-'+job
    owner_inputs=None
    if account!='lquangnhtt':
        assert args.cohort_kind=='no_vocal','Existing vocal packages remain at their original owners'
        transport_path=Path('outputs/v25/provenance')/f'mentor-novocal-{account}-r1.json'
        transport=json.loads(transport_path.read_text())
        assert transport['owner']==account and transport['kind']=='novocal'
        assert transport['state']=='PRIVATE_VERIFIED' and transport['private_verified'] and not transport['sharing_changes']
        assert transport['mac_audio_bytes']==transport['mac_model_bytes']==0
        pinmap={p['path']:p['sha256'] for p in transport['pins']}
        assert pinmap['t5-assets/result.json']==sha(assets)
        for row in result['rows']:
            for role in ['C','Cv','C_stems','Cv_stems']:
                assert pinmap['t5-assets/'+row[role+'_file']]==row[role+'_sha256']
        wheels_path=Path('outputs/v25/provenance')/f'wheels_{account}.json'
        local_wheels=json.loads(wheels_path.read_text())
        assert local_wheels['owner']==account and local_wheels['private_verified'] and not local_wheels['sharing_changes']
        assert all(r.startswith(account+'/sc203-') for r in [local_wheels['ref'],transport['ref']])
        owner_inputs=[local_wheels['ref'],transport['ref']]
        extra_inputs.extend([transport_path,wheels_path])
    spec = dict(job=job, account=account, kernel_ref=ref, code=args.code,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
        source_ids=[r['source_id'] for r in result['rows']], cohort_sha256=sha(cohort),cohort_kind=args.cohort_kind,
        assets_sha256=sha(assets), protocol_sha256=sha(protocol),
        bootstrap=prior['spec']['offline_bootstrap'], machine_wheels=wheels, visqol=scoring['spec']['visqol'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source = '''import base64,json,sys,zlib,subprocess,tarfile,hashlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if b['spec']['code']=='E1':
        pin=b['spec']['machine_wheels']
        archives=sorted(p for p in Path('/kaggle/input').rglob('machine-wheels.bin') if sha(p)==pin['wheel_archive_sha256'])
        assert archives
        target=Path('ear-wheels');target.mkdir()
        with tarfile.open(archives[0]) as tar:
            assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
            tar.extractall(target,filter='data')
        for w in pin['wheels']:assert sha(target/w['filename'])==w['sha256']
        required=[str(target/w['filename']) for w in pin['wheels'] if w['filename'].startswith('pyworld-')]
        assert len(required)==1
        subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*required],check=True)
    import torch
    torch.set_num_threads(2)
    with Path('ear-gate-tests.log').open('w') as log:
        subprocess.run([sys.executable,'test_ear_validation.py'],stdout=log,stderr=subprocess.STDOUT,check=True)
    from ear_pair_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    meta = dict(id=ref, title='SC203 v25 '+job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']+([receipt['ref']] if args.code=='E1' else []),
        kernel_sources=[parent['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    if owner_inputs:
        meta.update(dataset_sources=owner_inputs,kernel_sources=[])
    manifest = dict(account=account, kernel_ref=ref, code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [assets,models,pilot,cohort,protocol,note,*extra_inputs]],
        source_hashes=spec['source_hashes'], script_sha256=sha(folder/'run.py'), outputs=[],
        start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=43200, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='ear-pair/result.json', collect_roots=['ear-pair','ear-gate-tests.log','runtime-lock.json'],
        source_ids=spec['source_ids'], code=args.code, phase='validation', protocol_version=2,
        scientific_claim='synthetic sensitivity; W2 agreement remains required')
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=40,quota_hours=0,cpu_cap_hours=12,status='PREPARED')))


if __name__ == '__main__':
    main()
