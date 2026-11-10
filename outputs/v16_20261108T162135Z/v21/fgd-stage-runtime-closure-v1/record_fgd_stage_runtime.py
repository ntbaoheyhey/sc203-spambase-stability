"""Reconcile the original pinned metadata staging result, without opening F0."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter,progress,checkpoint,read,sha,utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
folder = base/'v20b/bootstrap-fgd-stage'
receipt = folder/'metadata-collection.json'
result_path = folder/'collected/fgd-stage-bootstrap/result.json'
assert subprocess.check_output(['git','show','HEAD:'+str(receipt)]) == receipt.read_bytes()
assert read(receipt)['status'] == 'COMPLETE'
dest = base/'v21/fgd-stage-runtime-closure-v1'
assert not dest.exists()
progress('PRE-STEP 5e/F0 metadata-staging runtime reconciliation: authority=AUTHORIZATION.md fix-3 preparation queue; duplicate check=sole original bootstrap/collection and unchanged original pilot seal hashes; account=none/GPU=0. Verify stored staging evidence only; no scientific scoring, model, audio or training.')
for pin in read(receipt)['files']:
    assert sha(pin['path']) == pin['sha256']
result = read(result_path)
assert result['status'] == 'PASS_PINNED_ORIGINAL_METADATA_STAGING'
assert result['tests'] == 8
assert result['scientific_metric_calls'] == result['model_calls'] == result['audio_files'] == result['gpu_hours'] == 0
assert result['original_evidence_rewritten'] is result['training_gate_opened'] is False
assert result['source_hashes'] == read(folder/'inputs.json')['source_hashes']
for name, digest in result['source_hashes'].items():
    if name.startswith('sonic_panel/'):
        assert sha(Path('src')/name) == digest
    elif name.startswith('tests/v21/'):
        assert sha(name) == digest
assert sha(result['original_collection']['path']) == result['original_collection']['sha256']
assert result['first']['hashes'] == result['reuse']['hashes']
assert len(result['reuse']['created']) == 0
count = result['first']['files']
assert count == len(result['first']['created']) == len(result['reuse']['reused']) == read(folder/'inputs.json')['expected_staged_files']
dest.mkdir()
record = dict(utc=utc(),status='VERIFIED_PINNED_ORIGINAL_METADATA_STAGING',
    documents=docs, original_result=dict(path=str(result_path),sha256=sha(result_path)),
    collection=dict(path=str(receipt),sha256=sha(receipt)),tests=result['tests'],
    staged_files=count,reused_files=count,original_evidence_rewritten=False,
    source_hashes_verified=True,runtime=result['runtime'],
    training_gate_opened=False,metric_calls=0,audio_files=0,gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
with Path('docs/v21/FGD_DESIGN.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — pinned original metadata staging verified\n\n'
        'The original sirvesta128 CPU bootstrap passed all eight staging tests in the pinned runtime, then staged **'+str(count)+' original metadata files** from the sealed train-dev pilot and its collection receipt. '
        'A second staging call reused all '+str(count)+' files with identical hashes and unchanged modification times, creating no files. All collected metadata hashes and current staging/test source hashes match the immutable bundle. '
        'Evidence: `'+str(dest/'receipt.json')+'`; original result `'+str(result_path)+'`. '
        'This verifies the local-receipt-to-Kaggle-mount path adapter. It used no audio, model, scientific metric or GPU and does not open F0. '
        'The full Phase R gate, original real-asset launch bindings, latent sigma calibration, measured session/device feasibility and fresh quota remain prerequisites.\n')
progress('RESULT 5e/F0 metadata staging: eight tests PASS, '+str(count)+' original files staged/reused with unchanged hashes; no scientific gate opened. Evidence='+str(dest/'receipt.json'))
checkpoint('v21 verify original metadata staging in pinned runtime',
    'Continue original Phase R metadata collection and complete-support reporting; retain all FGD scientific gates and ongoing train-dev baselines.',[dest,'docs/v21/FGD_DESIGN.md'])
print(json.dumps(dict(status=record['status'],tests=record['tests'],staged_files=count)),flush=True)
