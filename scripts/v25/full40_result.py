"""Resolve a terminal origin to a verified aggregate without rewriting history."""
import hashlib
import json
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified_json(folder, relative):
    manifest=json.loads((folder/'manifest.json').read_text());path=folder/'collected'/relative
    assert manifest['status']=='COMPLETE' and manifest.get('end_utc')
    entries=[e for e in manifest['outputs'] if e['path'].endswith('/collected/'+relative)]
    assert len(entries)==1 and path.stat().st_size==entries[0]['bytes'] and sha(path)==entries[0]['sha256']
    return json.loads(path.read_text()),manifest


def validate_link(origin_job, origin, plan, aggregate_job, aggregate, result, coverage, validation):
    """Pure metadata contract, separately accepted on Kaggle."""
    assert origin['status'] in ['ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'] and origin['end_utc']
    assert origin['phase']=='validation' and origin['code'] in [f'E{i}' for i in range(1,10)]
    assert len(origin['source_ids'])==len(set(origin['source_ids']))==40
    assert plan['origin']==origin_job and plan['origin_status']==origin['status'] and plan['campaigns']==1
    assert aggregate_job=='ear-pair-'+origin['code'].lower()+'-full40-aggregate-r1'
    assert aggregate['status']=='COMPLETE' and aggregate['phase']=='full40_aggregate'
    assert aggregate['resume_origin']==origin_job and aggregate['code']==origin['code']
    assert result['status']=='COMPLETE_EAR_PAIR_FULL40_AGGREGATE' and result['code']==origin['code']
    assert result['official_split']=='train' and not result['fresh_test_accessed'] and not result['adopted_for_W2']
    assert result['n_sources']==40 and result['source_ids']==origin['source_ids']
    remaining=plan['remaining_sources'];completed=plan['completed_sources']
    flat=[sid for part in plan['shards'] for sid in part['source_ids']]
    assert len(flat)==len(set(flat)) and set(flat)==set(remaining)
    assert not set(remaining)&set(completed) and set(remaining)|set(completed)==set(origin['source_ids'])
    assert len(remaining)+len(completed)==40
    for field in ['contract_sha256','frozen_worker_sha256']:
        assert aggregate[field]==result[field]==coverage[field]
    assert plan['contract_sha256']==result['contract_sha256']
    assert origin['source_hashes']['ear_pair_worker.py']==result['frozen_worker_sha256']
    assert result['original_status']==coverage['original_status']==origin['status']
    assert result['resume_origin']==coverage['resume_origin']==origin_job
    assert coverage['complete_identity_coverage'] and coverage['n_sources']==40
    for field in ['n_pairs','new_pairs','retained_pairs','source_ids','part_jobs','raw_origin_sha256']:
        assert result[field]==coverage[field]
    assert coverage['n_pairs']==coverage['new_pairs']+coverage['retained_pairs']
    assert coverage['part_jobs']==[p['job'] for p in plan['shards']]
    assert coverage['raw_origin_sha256']==plan['raw_sha256']
    assert set(validation)=={'primary_DSP','ViSQOL_shared_headroom'}
    assert all(v['phase']=='validation' for v in validation.values())


def resolve_full40_result(job, root='.'):
    root=Path(root);jobs=root/'outputs/v25/jobs';folder=jobs/job
    manifest=folder/'manifest.json'
    if not manifest.exists():return job
    origin=json.loads(manifest.read_text())
    if origin['status'] not in ['ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'] or origin.get('phase')!='validation':return job
    plan_path=root/'outputs/v25/provenance'/(job+'-continuation-plan.json')
    if not plan_path.exists():return job
    plan=json.loads(plan_path.read_text());target='ear-pair-'+origin['code'].lower()+'-full40-aggregate-r1'
    other=jobs/target;other_manifest=other/'manifest.json'
    if not other_manifest.exists() or json.loads(other_manifest.read_text())['status']!='COMPLETE':return job
    result,aggregate=verified_json(other,'ear-pair/result.json')
    coverage,_=verified_json(other,'ear-pair/coverage.json');validation,_=verified_json(other,'ear-pair/validation.json')
    validate_link(job,origin,plan,target,aggregate,result,coverage,validation)
    assert sha(other/'collected/ear-pair/validation.json')==result['validation_sha256']
    bound={entry['ref']:entry['sha256'] for entry in aggregate['inputs']}
    assert bound['outputs/v25/provenance/'+plan_path.name]==sha(plan_path)
    assert bound['outputs/v25/jobs/'+job+'/run.py']==sha(folder/'run.py')==origin['script_sha256']
    assert sha(other/'run.py')==aggregate['script_sha256']
    for entry in origin['outputs']:
        path=root/entry['path']
        assert sha(path)==entry['sha256'] and path.stat().st_size==entry['bytes']
        if path.parent.name=='ear-pair':assert plan['raw_sha256'][path.name]==entry['sha256']
    for part in plan['shards']:
        part_folder=jobs/part['job'];part_result,pm=verified_json(part_folder,'ear-pair/result.json')
        assert pm['resume_origin']==job and pm['source_ids']==part['source_ids']
        assert pm['contract_sha256']==plan['contract_sha256'] and part_result['status']=='COMPLETE_EAR_PAIR_CONTINUATION_PART'
        for entry in pm['outputs']:
            path=root/entry['path']
            if path.parent.name=='ear-pair':assert bound[entry['path']]==sha(path)==entry['sha256']
    proof,tm=verified_json(jobs/'ear-pair-full40-union-tests-r1','ear-pair/result.json')
    assert proof['all_pass'] and proof['tests']==10
    for name in ['full40_union.py','full40_aggregate_worker.py','full40_checkpoint.py','ear_full40_resume.py','ear_validation.py']:
        assert tm['source_hashes'][name]==aggregate['source_hashes'][name]
    return target
