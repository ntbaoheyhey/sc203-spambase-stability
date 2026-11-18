"""Replace held, never-submitted packages after exact PASS or the v28b ruling."""
import argparse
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
sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from dispatch_io import exact_ref_before_submit, write_json
from decision_parity_acceptance import accepted_parity, proof_arguments


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();proof_arguments(parser)
    parser.add_argument('--item', required=True, choices=['k1plus','k2','k3'])
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof, pm, pr = accepted_parity(args.parity_job, args.ruling)
    for pin in pm['outputs']:
        assert sha(pin['path']) == pin['sha256']
    worker = Path('scripts/v26/paired_score_worker.py')
    assert sha(worker) == pr['decision_score_source_hashes']['paired_score_worker.py']
    binding_path=Path('outputs/v28/provenance/v28a_profile_source_bindings.json')
    binding=json.loads(binding_path.read_text())
    assert binding['region_body_exact'] and binding['decision_worker_sha256']==sha(worker)
    assert binding['historical_score_source_hashes']==pr['historical_score_source_hashes']
    assert sha(binding['diff_path'])==binding['diff_sha256']
    hold = json.loads(Path('outputs/v28/provenance/v28a_prepared_hold.json').read_text())
    plans = []
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    # Validate every candidate before changing any package.
    for job in sorted(j for j in hold['jobs'] if j.startswith('v26-'+args.item+'-')):
        folder = Path('outputs/v25/jobs')/job
        m = json.loads((folder/'manifest.json').read_text())
        assert m['status'] == 'PREPARED' and m.get('v28a_profile_pending')
        assert not m.get('start_utc') and not m.get('submission_commit')
        status, absence = exact_ref_before_submit(m['account'], m['kernel_ref'])
        assert status is None, (m['kernel_ref'], status)
        b = unpack(folder/'run.py'); old_hashes = b['spec']['source_hashes']
        assert old_hashes == m['source_hashes']
        assert sha(folder/'run.py') == m['script_sha256']
        assert old_hashes['paired_score_worker.py'] == binding['legacy_support_score_source_hashes']['paired_score_worker.py']
        assert len(b['spec']['entries']) == 4 and b['spec']['source_ids'] == m['source_ids']
        b['files']['paired_score_worker.py'] = worker.read_text()
        b['spec']['source_hashes'] = dict(old_hashes)
        b['spec']['source_hashes']['paired_score_worker.py'] = sha(worker)
        b['spec']['scoring_profile'] = 'decision'
        b['spec']['code_commit'] = commit
        for n,s in b['files'].items():
            assert hashlib.sha256(s.encode()).hexdigest() == b['spec']['source_hashes'][n]
            if n.endswith('.py'): ast.parse(s, filename=n)
        old_code = (folder/'run.py').read_text()
        begin = old_code.index('BLOB="')+6; end = old_code.index('"', begin)
        blob = base64.b64encode(zlib.compress(json.dumps(b).encode(),9)).decode()
        code = old_code[:begin]+blob+old_code[end:]; ast.parse(code)
        assert len(code.encode()) < 1_000_000
        plans.append((folder,m,code,b['spec']['source_hashes'],absence))
    receipts = []
    for folder,m,code,hashes,absence in plans:
        backup = Path('outputs/v28/superseded_position_packages')/folder.name
        backup.mkdir(parents=True,exist_ok=False)
        originals = []
        for name in ['run.py','manifest.json','kernel-metadata.json']:
            src = folder/name; dst = backup/name; shutil.copyfile(src,dst)
            assert sha(src) == sha(dst)
            originals.append(dict(path=str(dst),sha256=sha(dst)))
        m['profile_transition'] = dict(profile='decision',parity_path=str(proof),parity_sha256=sha(proof),
            prior_script_sha256=m['script_sha256'],prior_source_hashes=m['source_hashes'],
            changed_source_files=['paired_score_worker.py'],originals=originals,
            exact_ref_before_repackage=absence,utc=datetime.now(timezone.utc).isoformat())
        m['source_hashes'] = hashes
        m['code_commit'] = commit
        m['scoring_profile'] = 'decision'
        m['script_sha256'] = hashlib.sha256(code.encode()).hexdigest()
        m['inputs'].extend(dict(ref=str(p),sha256=sha(p)) for p in [proof,worker,binding_path,Path('docs/v28/REQUEST_v28a.md'),Path('docs/v28/REQUEST_v28b.md')])
        del m['v28a_profile_pending']
        (folder/'run.py').write_text(code); write_json(folder/'manifest.json',m)
        receipts.append(dict(job=folder.name,script_sha256=m['script_sha256'],transition=m['profile_transition']))
    path = Path('outputs/v28/provenance')/('v28b_decision_packages_'+args.item+'.json')
    assert not path.exists(), 'Retain the previous transition receipt'
    write_json(path,dict(utc=datetime.now(timezone.utc).isoformat(),jobs=receipts,submitted=False,
                        active_jobs_changed=0,cohorts_changed=0,gate_changes=0))
    print(json.dumps(dict(repackaged=len(receipts),submitted=False,receipt=str(path))))


if __name__ == '__main__': main()
