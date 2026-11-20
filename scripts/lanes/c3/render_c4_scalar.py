"""Verify and render already-computed independent C4 scalar audit."""
from collections import Counter
import hashlib
import json
import subprocess
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    r, p = verified('c3-c4-mel-kl-r2')
    folder = ROOT/'outputs/lanes/c3/jobs/c3-c4-mel-kl-r2'
    m = json.loads((folder/'manifest.json').read_text())
    for path, digest in m['source_hashes'].items():
        raw = subprocess.check_output(['git', 'show', m['submission_commit']+':'+path], cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest() == digest, path
    assert hashlib.sha256((folder/'run.py').read_bytes()).hexdigest() == m['script_sha256']
    assert r['compute_location'] == 'Kaggle' and not r['c1_c4_modules_imported']
    assert len(r['rows']) == 30 and not r['aligned_verified']
    counts = {metric:dict(Counter(row['comparisons'][metric]['status'] for row in r['rows']))
              for metric in ['mel_ssim', 'kl']}
    assert all(c == {'MATCH_INDEPENDENT':30} for c in counts.values()), counts
    remote = json.loads((ROOT/'outputs/lanes/c3/provenance/c4_remote_rows.json').read_text())
    p.update(counts=counts, c1_merged_pin=r['c1_merged_pin'], c4_pin=r['c4_pin'],
        original_author_metric=r['original_author_metric'], versions=r['versions'],
        c1_c4_modules_imported=False, aligned_verified=False, waveform_proofs=r['waveform_proofs'],
        source_hashes_checked=m['source_hashes'], full_harness_certified=False,
        remote_row_receipt='outputs/lanes/c3/provenance/c4_remote_rows.json')
    lines = ['# C4 independent raw Mel-SSIM and KL audit', '',
        'All 30 raw rows for each of Mel-SSIM and native candidate-to-clean KL match independently under the unchanged C3 relative tolerance1e-9. Two fixed TRAIN sources1430325/1622914 cover C/X/S_off/S_on/P5 and whole/head/tail. Original waveform hashes and exact support are checked on Kaggle.', '',
        'The implementation uses the original SonicMaster-eval author recipe and separately installed hash-pinned libraries. Initial independent source9f4b2fac was pushed before C1/C4 implementation inspection. The disclosed second revision corrected the Python3.13 wheel and native KL argument direction. No C1/C4 module was imported.', '',
        'All ten C4 row files were independently fetched through the read-only API and their hashes match the retained C1 rows. Input, source and output hashes pass. All numerical comparisons ran on Kaggle; local work only verifies hashes and renders their statuses.', '',
        'This covers raw Mel-SSIM/KL only. PQ, ViSQOL, aligned lag/support, FAD, vocal/extension metrics and the full harness remain outside this result. C2 N still prohibits method/dev/confirm; there is no full baseline FREEZE or completed confirm to certify. Future fairness review must bind FREEZE, BASELINE_PLAN, read logs and one confirm pass.', '',
        'C1 merged pin: '+r['c1_merged_pin'], 'C4 immutable pin: '+r['c4_pin'],
        'Result: '+p['result_path'], 'SHA256: '+p['result_sha256'],
        'Submission commit: '+p['submission_commit']]
    (ROOT/'docs/lanes/c3/C4_SCALAR_VERIFICATION.md').write_text('\n'.join(lines)+'\n')
    (ROOT/'outputs/lanes/c3/provenance/c4_scalar_verified.json').write_text(json.dumps(p,indent=2)+'\n')
    print(json.dumps(dict(counts=counts,result_sha256=p['result_sha256'])))


if __name__ == '__main__':
    main()
