"""Verify saved Kaggle control metadata without executing scientific metrics."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    folder = Path('outputs/lanes/c3/jobs/c3-v33-type-controls-r1')
    manifest = json.loads((folder/'manifest.json').read_text())
    assert manifest['campaign'] == 'v33' and manifest['status'] == 'COMPLETE'
    assert manifest['private_verified'] and manifest['version'] == 1
    raw = (folder/'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert subprocess.check_output(['git','show',manifest['submission_commit']+':'+str(folder/'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body
                if isinstance(n, ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    for name, content in payload['files'].items():
        assert sha(content.encode()) == payload['spec']['source_hashes'][name]
    for row in manifest['outputs']:
        data = Path(row['path']).read_bytes()
        assert len(data) == row['bytes'] and sha(data) == row['sha256']
    path = folder/'collected'/manifest['result_path']
    result = json.loads(path.read_text())
    types = ['xband','mic','bright','dark','airy','boom','clarity','mud','warm','vocal',
             'comp','punch','small','big','mix','real','clip','volume','stereo']
    expected = ['attribute_'+kind for kind in types] + ['volume_error_order',
        'rt60_impulse_decay_order','lsd_identity_gain_stereo','input_missingness_guards']
    assert [r['name'] for r in result['controls']] == expected
    assert result['status'] == 'PASS' and result['failures'] == []
    assert result['n_pass'] == result['n_controls'] == 23
    assert all(r['status']=='PASS' for r in result['controls'])
    assert result['scientific_data_used'] is False
    assert result['source_sha256'] == sha(payload['files']['src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py'].encode())
    receipt = dict(verified_utc=datetime.now(timezone.utc).isoformat(),
        kernel_ref=manifest['kernel_ref'],version=manifest['version'],
        submission_commit=manifest['submission_commit'],script_sha256=manifest['script_sha256'],
        result_path=str(path),result_sha256=sha(path.read_bytes()),
        n_controls=23,n_pass=23,source_hashes=payload['spec']['source_hashes'],
        status='VERIFIED_CONTROL_PASS',scope=result['scope'],
        local_scientific_computation=False)
    target = Path('outputs/lanes/c3/provenance/type_controls_verified_v33.json')
    target.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='source_hashes'}))


if __name__=='__main__':
    main()
