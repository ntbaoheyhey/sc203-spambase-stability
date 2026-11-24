"""Exact C2/C3 native-latent delivery, preserving the existing E2 contract."""
import copy
import hashlib
import json
from pathlib import Path, PurePosixPath

from src.lanes.c4.baselines.dft0_command import derive_dft0
from src.lanes.c4.baselines.v33_contract import require
from src.lanes.c4.baselines.v33_dft0_delivery import argv_from_spec, derive_spec
from src.lanes.c4.baselines.v33_training import validate_training

E3_TESTED_PATHS = (
    'scripts/lanes/c4/guards.py', 'scripts/lanes/c4/job_c4.py',
    'scripts/lanes/c4/v33_dft0_e3_worker.py', 'scripts/lanes/c4/prepare_v33_e3.py',
    'scripts/lanes/c4/v33_e3_controls_worker.py', 'scripts/lanes/c4/prepare_v33_e3_controls.py',
    'src/lanes/c4/baselines/v33_training.py', 'src/lanes/c4/baselines/v33_dft0_delivery.py',
    'src/lanes/c4/baselines/v33_e3_delivery.py', 'src/lanes/c4/baselines/v33_resume.py',
    'src/lanes/c4/baselines/v33_contract.py', 'src/lanes/c4/baselines/v33_precision.py',
    'src/lanes/c4/baselines/dft0_command.py', 'tests/lanes/c4/test_v33_e3.py',
    'tests/lanes/c4/test_v33_training.py', 'tests/lanes/c4/test_v33_resume.py',
)

RECIPE_SHA = 'a571502d37c369ab3cdbb1e808a60e6a5e4aa01ba55b241fe802087c0a2080cc'
CODE = 'dae668e5c6314fb41081e9305cefb302917c974b'


def validate_e3_proof(root, proof):
    require(proof.get('all_pass') is True and proof.get('private_verified') is True
            and proof.get('phase') == 'guard-test', 'Verified E3 CPU controls required')
    for name in E3_TESTED_PATHS:
        expected = hashlib.sha256((Path(root)/name).read_bytes()).hexdigest()
        require(proof['source_hashes'].get(name) == expected, 'Untested E3 helper: '+name)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def validate_e3_delivery(delivery):
    require(delivery.get('schema') == 'sc203-c4-dft0-e3-v1','Unexpected E3 delivery')
    source=delivery['intake']; shared=source['shared_recipe']; data=shared['c3_data']
    require(digest(source['shared_recipe_text']) == source['shared_recipe_sha256'] == RECIPE_SHA
            and json.loads(source['shared_recipe_text']) == shared,'Shared E3 ACK recipe changed')
    require(shared['code_commit'] == source['c2_code_commit'] == CODE,'E3 science code changed')
    contract=validate_training(delivery['training_contract'])
    require(contract['bucket']=='E3_DFT0_R1' and contract['server_timeout_s']==14400
            and contract['setup_allowance_s']==180,'First E3 session budget changed')
    original,derived=delivery['c2_spec'],delivery['dft0_spec']
    require(original['recipe']==shared['recipe'] and original['c3_data']==data
            and original['code_commit']==CODE and original['runtime']==source['runtime'],
            'E3 C2 runtime/data/recipe changed')
    require(derive_spec(original,derived['output_name'])==derived,'Only no_x/output may differ')
    require(contract['iad_argv']==argv_from_spec(original)
            and contract['dft0_argv']==derive_dft0(contract['iad_argv'],output=derived['output_name']),
            'E3 argv differs from executable spec')
    require(contract['manifest_sha256']==data['result_sha256']
            and contract['latent_contract_sha256']==data['contract_sha256']
            and contract['split_lock_sha256']==data['split_lock_sha256']
            and contract['c3_commit']==data['c3_release_commit'],'E3 native release binding changed')
    files=source['c2_files']; proof=source['c2_proof']; expected=set()
    for path, expected_hash in proof['source_hashes'].items():
        name=path.removeprefix('src/lanes/c2/') if path.startswith('src/') else PurePosixPath(path).name
        expected.add(name)
        require(digest(files[name])==expected_hash==source['consumer_source_hashes'][path],
                'Untested E3 source: '+path)
        if path.startswith('src/') and path.endswith('.py'):
            require(contract['c2_file_hashes'].get(path)==expected_hash,'E3 scientific source not bound')
    science={p:h for p,h in proof['source_hashes'].items() if p.startswith('src/') and p.endswith('.py')}
    require(contract['c2_file_hashes']==science,'Unexpected E3 scientific source')
    expected.update(['bind_latent_release.py','validation_worker.py','C3_TRAIN_manifest.json'])
    require(set(files)==expected and original['embedded_hashes']==source['file_hashes']
            =={n:digest(v) for n,v in files.items()},'Unexpected E3 payload or changed bytes')
    for path,text in source['transport_sources'].items():
        require(digest(text)==source['transport_hashes'][path],'Changed C2 transport: '+path)
    require(files['bind_latent_release.py']==source['transport_sources']['scripts/lanes/c2/bind_latent_release.py']
            and files['validation_worker.py']==source['transport_sources']['scripts/lanes/c2/iad_worker.py'],
            'Executable transport differs from intake')
    require(digest(files['bind_latent_release.py'])==source['consumer_source_hashes']['scripts/lanes/c2/bind_latent_release.py']
            and source['transport_hashes']['scripts/lanes/c2/k0_wheel_runtime.py']
            ==source['consumer_source_hashes']['scripts/lanes/c2/k0_wheel_runtime.py'],
            'Consumer did not cover release/runtime binding')
    selected=json.loads(files['C3_TRAIN_manifest.json']);parent=json.loads(source['parent_manifest_text'])
    require(digest(files['C3_TRAIN_manifest.json'])==data['result_sha256']
            and digest(source['parent_manifest_text'])==data['mounted_result_sha256'],
            'C3 selected or parent manifest changed')
    require(selected['status']=='COMPLETE' and selected['n_complete']==selected['n_requested']==147
            and not selected['failures'] and not selected['remaining_ids']
            and parent['status']=='PARTIAL_CHECKPOINT' and parent['n_complete']==147
            and parent['n_requested']==200 and selected['items']==parent['items'][:147],
            'Selected release must preserve original ordered native items')
    require(all(r['split']=='POOL_TRAIN' for r in selected['items'])
            and source['source_ids']==[r['source_id'] for r in selected['items']]
            and len(set(source['source_ids']))==147,'Protected, duplicate or reordered source')
    require(proof['status']=='VERIFIED_IAD_E3_NCT_CONSUMER' and proof['science_code_commit']==CODE
            and proof['c3_data']==data and proof['tests_passed']==12,'Wrong consumer delivery')
    raw=source['consumer_result_text'];result=json.loads(raw)
    require(digest(raw)==proof['result_sha256']==contract['mechanics_result_sha256'],
            'E3 consumer result changed')
    require(source['consumer_source']['private'] is True and source['consumer_source']['version']==proof['version']==1
            and source['consumer_source']['source_sha256']==proof['script_sha256'],'Consumer source is not private/pinned')
    require(result['status']=='COMPLETE_IAD_NCT_CONSUMER' and result['all_pass'] is True
            and len(result['tests'])==12 and all(r.get('pass',r.get('pass_',False)) for r in result['tests'])
            and result['real_data_model_calls']==result['quality_metrics_computed']==0,'Consumer failed or scope changed')
    rows=result['consumer']['rows']
    require(result['consumer']['n_sources']==result['consumer']['n_rows']==len(rows)==147
            and result['consumer']['paired_no_x_coordinates']
            and [(r['source_id'],r['row_id']) for r in rows]==[(r['source_id'],r['row_id']) for r in selected['items']]
            and all(r['C_X_hashes_verified'] and r['shape']==[2,64,645] for r in rows),'Incomplete native consumer')
    require(delivery['kernel_sources']==source['kernel_sources']
            and delivery['kernel_source_pins']==source['kernel_source_pins']
            and delivery['dataset_sources']==source['dataset_sources'],'Runtime mount binding changed')
    return delivery


def build_delivery(source):
    shared=source['shared_recipe'];data=shared['c3_data'];proof=source['c2_proof']
    original=dict(mode='train',output_name='iad-train',code_commit=shared['code_commit'],
        recipe=copy.deepcopy(shared['recipe']),c3_data=copy.deepcopy(data),runtime=source['runtime'],
        embedded_hashes=source['file_hashes'])
    derived=derive_spec(original,'c4-v33-dft0-e3-r1')
    contract=dict(schema='sc203-c4-training-v1',study='v33',split='POOL_TRAIN',official_split='train',
        bucket='E3_DFT0_R1',allocated_gpus=2,c2_commit=shared['code_commit'],c3_commit=data['c3_release_commit'],
        manifest_sha256=data['result_sha256'],split_lock_sha256=data['split_lock_sha256'],
        latent_contract_sha256=data['contract_sha256'],mechanics_result_sha256=proof['result_sha256'],
        c2_ack_message='C2-061/C2-062; C4-067 exact recipe ACK',
        c2_file_hashes={p:h for p,h in proof['source_hashes'].items() if p.startswith('src/') and p.endswith('.py')},
        iad_argv=argv_from_spec(original),server_timeout_s=14400,setup_allowance_s=180)
    contract['dft0_argv']=derive_dft0(contract['iad_argv'],output=derived['output_name'])
    delivery=dict(schema='sc203-c4-dft0-e3-v1',intake=source,c2_spec=original,dft0_spec=derived,
        training_contract=contract,kernel_sources=source['kernel_sources'],
        kernel_source_pins=source['kernel_source_pins'],dataset_sources=source['dataset_sources'])
    return validate_e3_delivery(delivery)


def training_arguments(spec, *, manifest, data_root, vae_dir, output):
    """The same Namespace as C2 main_sonic; only no_x/output differ."""
    data=spec['c3_data']
    return dict(spec['recipe'],manifest=str(manifest),manifest_sha256=data['result_sha256'],
        split_lock_sha256=data['split_lock_sha256'],latent_contract_sha256=data['contract_sha256'],
        data_root=str(data_root),vae_dir=str(vae_dir),output=str(output),code_commit=spec['code_commit'])
