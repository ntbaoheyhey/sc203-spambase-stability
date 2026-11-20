"""Kaggle-only replay of an unchanged C1 receipt in a clean snapshot clone."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def run_reproduction(payload):
    assert Path.cwd().parts[:3]==('/','kaggle','working'),'Kaggle only'
    started=time.monotonic()
    root=(Path.cwd()/'c3-v7-work').resolve();root.mkdir()
    source=root/'source-repository';source.mkdir()
    files={'original_run.py':payload['original_source'],'RECEIPT.md':payload['receipt_text']}
    for name,text in files.items():(source/name).write_text(text)
    assert hashlib.sha256((source/'original_run.py').read_bytes()).hexdigest()==payload['script_sha256']
    def command(args,cwd):
        return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.STDOUT)
    command(['git','init','-q','-b','c3-replay'],source)
    command(['git','add','original_run.py','RECEIPT.md'],source)
    command(['git','-c','user.name=SC203 C3','-c','user.email=c3@sc203.invalid',
             'commit','-q','-m','Exact transported H5 receipt snapshot'],source)
    snapshot_commit=command(['git','rev-parse','HEAD'],source).strip()
    clone=root/'fresh-clone'
    command(['git','clone','--no-local','--no-hardlinks',str(source),str(clone)],root)
    assert command(['git','status','--porcelain'],clone)==''
    assert command(['git','rev-parse','HEAD'],clone).strip()==snapshot_commit
    assert hashlib.sha256((clone/'original_run.py').read_bytes()).hexdigest()==payload['script_sha256']
    # Exact command specified in the transported receipt, no import into C3.
    subprocess.run([sys.executable,'-B','original_run.py'],cwd=clone,check=True)
    got=json.loads((clone/'h5-holm/result.json').read_text())
    expected=payload['expected_result']
    keys=['status','study','family_size','endpoints_per_claim','alpha','bootstrap_draws','seed',
          'all_endpoints_complete','rows','prereg_sha256','payload_sha256','source_hashes',
          'numpy_version','retrospective','original_verdicts_changed','composite_win_fwer',
          'official_split','test_accessed','model_calls','metric_calls']
    checks={key:got[key]==expected[key] for key in keys}
    artifact_checks=[]
    out=Path('c3-reproduction');out.mkdir()
    for pin in expected['files']:
        path=clone/'h5-holm'/pin['path'];raw=path.read_bytes()
        digest=hashlib.sha256(raw).hexdigest()
        artifact_checks.append(dict(path=pin['path'],sha256=digest,expected_sha256=pin['sha256'],exact_match=digest==pin['sha256']))
        (out/path.name).write_bytes(raw)
    assert all(checks.values()) and all(row['exact_match'] for row in artifact_checks)
    result=dict(status='COMPLETE_C3_RECEIPT_REPLAY',compute_location='Kaggle',
        original_source_commit=payload['original_source_commit'],original_script_sha256=payload['script_sha256'],
        snapshot_commit=snapshot_commit,clone_clean_before_run=True,clone_from_transported_source_snapshot=True,
        full_private_github_repository_cloned=False,root_readme_reproduction_certified=False,
        unchanged_original_source=True,scientific_field_checks=checks,artifact_checks=artifact_checks,
        outcome='Exact H5 table and source-delta artifact replay',independent_statistical_implementation=False,
        independent_h5_receipt=payload['independent_h5_receipt'],wall_s=time.monotonic()-started,
        limitations=['The private GitHub repository was not cloned; no credentials were transported',
                    'This clean snapshot clone checks one self-contained original H5 receipt, not all repository dependencies',
                    'Original C1 implementation is intentionally replayed; independent H5 verification is a separate C3 result',
                    'Root README still describes the legacy pilot and does not provide the current Paper A route'])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],artifacts=artifact_checks)),flush=True)
