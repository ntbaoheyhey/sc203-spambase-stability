"""Verify hashes and render the remote receipt-replay result."""
import hashlib
import json
import subprocess
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    result, proof = verified('c3-reproduce-h5-r1')
    assert result['compute_location'] == 'Kaggle'
    assert result['clone_clean_before_run'] and result['unchanged_original_source']
    assert result['clone_from_transported_source_snapshot']
    assert not result['full_private_github_repository_cloned']
    assert not result['root_readme_reproduction_certified']
    assert not result['independent_statistical_implementation']
    assert all(result['scientific_field_checks'].values())
    folder = ROOT/'outputs/lanes/c3/jobs/c3-reproduce-h5-r1'
    manifest = json.loads((folder/'manifest.json').read_text())
    assert hashlib.sha256((folder/'run.py').read_bytes()).hexdigest() == manifest['script_sha256']
    for ref, sha in manifest['source_hashes'].items():
        raw = subprocess.check_output(['git','show',manifest['submission_commit']+':'+ref], cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest() == sha
    for check in result['artifact_checks']:
        raw = (folder/'collected/c3-reproduction'/check['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == check['sha256'] == check['expected_sha256']
        assert check['exact_match']
    proof.update(artifact_checks=result['artifact_checks'],
                 scientific_field_checks=result['scientific_field_checks'],
                 source_snapshot_clone_clean=True, full_private_repository_reproduction=False,
                 root_readme_reproduction_certified=False, independent_statistical_implementation=False)
    (ROOT/'outputs/lanes/c3/provenance/reproduction_verified.json').write_text(json.dumps(proof,indent=2)+'\n')
    lines = ['# C3 H5 receipt replay', '',
        'PASS for one unchanged H5 implementation on Kaggle in a clean clone of a transported source snapshot.',
        'The H5 table and source-delta artifacts match the original SHA256 values exactly. Every recorded scientific-field comparison passes. Local validation checked inputs, collected outputs, submitted script and source bytes at the submission commit.',
        '',
        'This intentionally replays C1 code. Independent H5 arithmetic was verified separately in PRIMARY_VERIFICATION.md. The private GitHub repository was not cloned; root README, private access and full repository reproduction remain open in REPRO_GAPS.md.',
        '',
        'Submission commit: '+proof['submission_commit']+'.',
        'Result: '+proof['result_path']+'; SHA256 '+proof['result_sha256']+'.',
        'Original H5 source commit: '+result['original_source_commit']+'.',
        'Original script SHA256: '+result['original_script_sha256']+'.']
    (ROOT/'docs/lanes/c3/REPRODUCTION_VERIFICATION.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(status='VERIFIED_H5_RECEIPT_REPLAY', result_sha256=proof['result_sha256'],
                          full_private_repository_reproduction=False)))


if __name__ == '__main__':
    main()
