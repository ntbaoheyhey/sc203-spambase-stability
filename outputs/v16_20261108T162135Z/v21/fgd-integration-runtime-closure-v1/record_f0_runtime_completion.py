"""Document the original synthetic integration result without opening F0."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

docs=reenter()
base=Path('outputs/v16_20261108T162135Z')
folder=base/'v20b/bootstrap-f0-integration'
receipt=folder/'metadata-collection.json'
result_path=folder/'collected/fgd-integration-bootstrap/result.json'
assert subprocess.check_output(['git','show','HEAD:'+str(receipt)])==receipt.read_bytes()
assert read(receipt)['status']=='COMPLETE'
progress('PRE-STEP 5e/F0 synthetic-runtime reconciliation: authority=AUTHORIZATION.md fix-3 preparation queue; duplicate check=original completed bootstrap and its sole collection receipt; account=none/GPU=0. Verify stored synthetic-test evidence only, no new tests/models/metrics/training.')
for pin in read(receipt)['files']:
    assert sha(pin['path'])==pin['sha256']
result=read(result_path)
assert result['status']=='PASS_SYNTHETIC_F0_INTEGRATION_CONTRACTS'
assert result['tests']==result['expected_tests']==98
assert result['failures']==result['errors']==result['scientific_metric_calls']==result['new_gpu_hours']==0
assert result['real_audio_used'] is result['pretrained_models_loaded'] is result['training_gate_opened'] is False
assert result['source_hashes']==read(folder/'inputs.json')['source_hashes']
for name,digest in result['source_hashes'].items():
    if name.startswith('sonic_panel/'):
        assert sha(Path('src')/name)==digest
    elif name.startswith('tests/v21/'):
        assert sha(name)==digest
dest=base/'v21/fgd-integration-runtime-closure-v1';dest.mkdir(exist_ok=False)
record=dict(utc=utc(),status='VERIFIED_PINNED_SYNTHETIC_F0_INTEGRATION',original_result=dict(path=str(result_path),sha256=sha(result_path)),original_collection=dict(path=str(receipt),sha256=sha(receipt)),tests=98,source_hashes_verified=True,runtime=result['runtime'],training_gate_opened=False,metric_calls=0,gpu_hours=0,documents=docs)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+utc()+' — pinned remote integration verified\n\n'
        'The sole original mnhcutephoomaique integration bootstrap completed all **98 synthetic tests**, with zero failures/errors, under the unchanged pinned Kaggle runtime. '
        'Collected hashes and current implementation/test source hashes match its immutable bundle. This covers adapter, training-loss, budget, calibration, original-asset binding, paired rendering, sealed-Cv reuse, scoring and F0-gate contracts. '
        'It used no real audio or pretrained models and made zero scientific metric calls/GPU allocations. '
        'Evidence: `'+str(dest/'receipt.json')+'`; original result `'+str(result_path)+'`. '
        'This resolves the synthetic runtime prerequisite only. Full-support Phase R, real mounted-asset staging, measured device/session feasibility and immutable launch bindings still gate F0; no feasibility or quality pass is claimed.\n')
progress('RESULT 5e/F0 synthetic-runtime reconciliation: 98 tests PASS with matching original/current source hashes; gate remains closed. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 verify pinned F0 integration contracts','Continue original Phase R and baseline owners; prepare remaining unlaunched F0 asset/staging contracts while all scientific gates remain binding.',[dest,'docs/v21/FGD_DESIGN.md'])
