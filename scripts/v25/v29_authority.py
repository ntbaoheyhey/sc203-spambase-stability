"""Read-only admission checks for the explicitly approved v29b test subset."""
import hashlib
import json
from pathlib import Path
import subprocess


def allowed(manifest):
    if manifest.get('v29_authority') != 'docs/v29/PREREG_LOCALISATION.md':
        return False
    if manifest.get('phase') == 'train_selection':
        return manifest.get('new_test_compute') is False
    if manifest.get('phase') not in {'test_staging','test_separation','test_scoring','test_aggregate'}:
        return False
    if manifest.get('new_test_compute') is not True:
        return False
    proof = Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    cohort = Path('outputs/v29/cohorts/test60.json')
    prereg = Path('docs/v29/PREREG_LOCALISATION.md')
    request = Path('docs/v29/REQUEST_v29b.md')
    for p in [proof,cohort,prereg,request]:
        if not p.is_file():
            return False
        committed=subprocess.run(['git','show','HEAD:'+str(p)],capture_output=True)
        if committed.returncode or committed.stdout != p.read_bytes():
            return False
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    receipt=json.loads(proof.read_text());c=json.loads(cohort.read_text())
    return (receipt['status']=='PASS_V29B_RESIDUAL_SELECTION_RULING'
        and receipt['test_launch_allowed'] is True
        and receipt['selected_models']==['htdemucs','scnet_small','melband_kj']
        and receipt['test_cohort_sha256']==digest(cohort)==manifest.get('cohort_sha256')
        and receipt['prereg_sha256']==digest(prereg)
        and receipt['request_sha256']==digest(request)
        and manifest.get('selection_sha256')==digest(proof)
        and manifest.get('residual_mode') is True
        and len(c['source_ids'])==60 and len(set(c['source_ids']))==60
        and bool(manifest.get('source_ids'))
        and len(set(manifest['source_ids']))==len(manifest['source_ids'])
        and set(manifest['source_ids']).issubset(c['source_ids']))
