"""Independently bind C2 consumer147 and C3 native TRAIN metadata; no arrays."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

DELIVERY = 'f1cb9334fef88612b663ec59b70c29e1c16e4e76'
SCIENCE = 'dae668e5c6314fb41081e9305cefb302917c974b'
SHARED_SHA = 'a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc'
BASE = Path('outputs/lanes/c4/inputs/v33')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(commit, name):
    return subprocess.check_output(['git','show',commit+':'+name])


def main():
    check_local(ROOT)
    target = BASE/'dft0_e3_sources.json'; assert not target.exists()
    shared_raw = read(DELIVERY,'outputs/lanes/c2/shared_e3_recipe_v33.json')
    assert digest(shared_raw) == SHARED_SHA
    shared = json.loads(shared_raw); data = shared['c3_data']
    proof_raw = read(DELIVERY,'outputs/lanes/c2/iad_e3_consumer_verified_v33.json')
    proof = json.loads(proof_raw)
    assert proof['status']=='VERIFIED_IAD_E3_NCT_CONSUMER' and proof['science_code_commit']==SCIENCE
    assert proof['n_sources']==proof['n_rows']==147 and proof['tests_passed']==12
    assert proof['c3_data']==data and proof['all_items_original_order'] and proof['paired_no_x_coordinates']
    folder='outputs/lanes/c2/jobs/c2-iad-consumer-e3-r1/'
    manifest=json.loads(read(DELIVERY,folder+'manifest.json'))
    assert manifest['status']=='COMPLETE' and manifest['version']==1 and manifest['private_verified']
    api=authenticate('hngnguynqucc'); consumer_source=metadata(api,'kernel',proof['kernel_ref'])
    assert consumer_source['private'] and consumer_source['version']==1
    assert consumer_source['source_sha256']==manifest['script_sha256']==proof['script_sha256']
    consumer_raw=remote_small(api,proof['kernel_ref'],manifest['result_path'],proof['result_sha256'])
    assert consumer_raw==read(DELIVERY,proof['result_path'])
    consumer=json.loads(consumer_raw)
    assert consumer['all_pass'] and len(consumer['tests'])==12
    assert all(row.get('pass',row.get('pass_',False)) for row in consumer['tests'])
    assert consumer['real_data_model_calls']==consumer['quality_metrics_computed']==0
    selected_raw=read(DELIVERY,data['result_path']);parent_raw=read(DELIVERY,data['mounted_result_path'])
    assert digest(selected_raw)==data['result_sha256'] and digest(parent_raw)==data['mounted_result_sha256']
    selected,parent=json.loads(selected_raw),json.loads(parent_raw)
    assert selected['status']=='COMPLETE' and selected['n_complete']==selected['n_requested']==147
    assert parent['status']=='PARTIAL_CHECKPOINT' and parent['n_complete']==147 and parent['n_requested']==200
    assert selected['items']==parent['items'][:147] and not selected['failures'] and not selected['remaining_ids']
    assert all(item['split']=='POOL_TRAIN' for item in selected['items'])
    crows=consumer['consumer']['rows']
    assert consumer['consumer']['paired_no_x_coordinates'] and len(crows)==147
    assert [(r['source_id'],r['row_id']) for r in crows]==[(r['source_id'],r['row_id']) for r in selected['items']]
    assert all(r['C_X_hashes_verified'] and r['shape']==[2,64,645] and r['native_window_counts']==[550,120] for r in crows)
    prior=json.loads((BASE/'dft0_full_e2_delivery.json').read_text())
    binding=prior['stage_binding'];pool_raw=read(binding['pool_commit'],binding['pool_path'])
    assert digest(pool_raw)==binding['pool_file_sha256']
    assert [r['source_id'] for r in selected['items']]==json.loads(pool_raw)['source_ids'][:147]
    files={}
    for path, expected in proof['source_hashes'].items():
        raw=read(SCIENCE,path);assert digest(raw)==expected==manifest['source_hashes'][path]
        relative=path.removeprefix('src/lanes/c2/') if path.startswith('src/') else Path(path).name
        files[relative]=raw.decode()
    source_paths=['scripts/lanes/c2/bind_latent_release.py','scripts/lanes/c2/k0_wheel_runtime.py',
                  'scripts/lanes/c2/gpu_preflight.py','scripts/lanes/c2/iad_worker.py',
                  'scripts/lanes/c2/iad_sonic_worker.py','scripts/lanes/c2/sonic_training_contract.py']
    transport={name:read(DELIVERY,name).decode() for name in source_paths}
    for name in ['scripts/lanes/c2/bind_latent_release.py','scripts/lanes/c2/k0_wheel_runtime.py']:
        assert digest(transport[name].encode())==manifest['source_hashes'][name]
    files['bind_latent_release.py']=transport['scripts/lanes/c2/bind_latent_release.py']
    files['validation_worker.py']=transport['scripts/lanes/c2/iad_worker.py']
    files['C3_TRAIN_manifest.json']=selected_raw.decode()
    api=authenticate('hoangan269');latent_source=metadata(api,'kernel',data['kernel_ref'])
    assert latent_source['private'] and latent_source['version']==1
    assert remote_small(api,data['kernel_ref'],'c3-v33-latents/result.json',data['mounted_result_sha256'])==parent_raw
    c3_job=json.loads(read(data['c3_release_commit'],'outputs/lanes/c3/jobs/c3-v33-latent-train-p000-r1/manifest.json'))
    assert c3_job['script_sha256']==latent_source['source_sha256'] and c3_job['version']==1
    k0='aajayagh/sc203-v25-k0-stage-aajayagh-r1';k0_source=metadata(api,'kernel',k0)
    assert k0_source['private'] and k0_source['version']==1
    runtime_raw=read(DELIVERY,'outputs/lanes/c2/v33_runtime.json')
    assert digest(runtime_raw)==manifest['source_hashes']['outputs/lanes/c2/v33_runtime.json']
    result=dict(schema='sc203-c4-e3-sources-v1',utc=datetime.now(timezone.utc).isoformat(),
        c2_delivery_commit=DELIVERY,c2_code_commit=SCIENCE,shared_recipe_text=shared_raw.decode(),
        shared_recipe_sha256=SHARED_SHA,shared_recipe=shared,c2_proof=proof,
        consumer_source=consumer_source,consumer_result_text=consumer_raw.decode(),
        consumer_source_hashes=manifest['source_hashes'],c2_files=files,
        file_hashes={n:digest(v.encode()) for n,v in files.items()},transport_sources=transport,
        transport_hashes={n:digest(v.encode()) for n,v in transport.items()},
        parent_manifest_text=parent_raw.decode(),runtime=json.loads(runtime_raw),
        kernel_sources=[k0,data['kernel_ref']],kernel_source_pins=[k0_source,latent_source],
        dataset_sources=[],source_ids=[r['source_id'] for r in selected['items']],
        local_audio_reads=0,local_model_calls=0,scope='Independent private consumer147/source/release binding; no E3 training claim')
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(path=str(target),sha256=digest(target.read_bytes()),sources=147,tests=12)))


if __name__=='__main__':
    main()
