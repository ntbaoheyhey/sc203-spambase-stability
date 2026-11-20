"""Render hash-bound Kaggle robustness output without local statistics."""
import hashlib
import json
import subprocess
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    result, proof = verified('c3-robustness-r1')
    folder = ROOT/'outputs/lanes/c3/jobs/c3-robustness-r1'
    manifest = json.loads((folder/'manifest.json').read_text())
    for ref, digest in manifest['source_hashes'].items():
        raw = subprocess.check_output(['git', 'show', manifest['submission_commit']+':'+ref], cwd=ROOT)
        assert hashlib.sha256(raw).hexdigest() == digest, ref
    assert hashlib.sha256((folder/'run.py').read_bytes()).hexdigest() == manifest['script_sha256']
    assert result['status'] == 'COMPLETE_C3_POSTHOC_ROBUSTNESS'
    assert result['compute_location'] == 'Kaggle' and result['post_hoc']
    assert len(result['vectors']) == 8
    assert not result['full_composite_win_robustness'] and not result['perceptual_noise_floor_established']
    for row in result['vectors']:
        assert len(row['leave_one_out']) == 64
        assert [d['count'] for d in row['worst_case_deletion']] == [1, 2, 4, 8]
        assert row['loo_all_lower_positive']
        assert all(d['positive_lower'] for d in row['worst_case_deletion'])
    lines = ['# Post-hoc robustness audit', '',
        'All eight tail-effect vectors retain positive pointwise percentile lower bounds after every single-source deletion and after the recorded adverse deletions of the largest 1, 2, 4 or 8 effects. These are descriptive sensitivity analyses, not a new confirmatory decision or full five-gate WIN certification.', '',
        'Source, input and output hashes were checked. All numerical work ran on Kaggle with 10000 draws and the seeds in V5_CONTRACT.md. The Mac only validated hashes and rendered saved fields.', '',
        '| Study | Mode | Metric | Lowest LOO lower bound | Delete-largest-8 mean [lower, upper] |',
        '|---|---|---|---:|---|']
    for row in result['vectors']:
        d = row['worst_case_deletion'][-1]
        lines.append(f"| {row['study']} | {row['mode']} | {row['metric']} | {row['loo_lower_range'][0]:.6f} | {d['mean']:.6f} [{d['lower']:.6f}, {d['upper']:.6f}] |")
    lines += ['', 'Removing sources chosen by their observed effects makes the deletion intervals unsuitable for post-selection coverage claims. The saved result retains all source identities and each deletion result. Raw and aligned endpoints show the same sign pattern in this audit; this does not establish equivalence between processing modes.', '',
        '## n16 design sensitivity', '',
        '| One-sided alpha | Power at standardized excess 0.5 | Excess for 80% power |',
        '|---:|---:|---:|']
    for row in result['design_power']:
        point = next(p for p in row['curve'] if p['standardized_excess'] == .5)
        lines.append(f"| {row['alpha']:.8f} | {point['power']:.6f} | {row['standardized_excess_for_80pct']:.6f} |")
    lines += ['', 'These are iid Gaussian paired-t sensitivity calculations. They are not observed power, exact bootstrap power, or power of the OR/NI/composite decision. H3/H4 NULL does not establish equivalence.', '',
        '## Limits', '',
        'Metadata establishes 64 distinct source identifiers and clean-file byte hashes. Artist, album and same-recording membership remain unavailable; distinct bytes do not prove independent sampling units. No artist-cluster bootstrap was invented. Paired standardized effects measure variation across sources, not a perceptual noise floor; neither audibility nor a human just-noticeable difference is established.', '',
        'Full NI-gate deletion sensitivity, checkpoint exposure and cluster dependence remain open. No locked estimator, margin, cohort or verdict was changed.', '',
        'Result: '+proof['result_path'], 'SHA256: '+proof['result_sha256'],
        'Submission commit: '+proof['submission_commit']]
    (ROOT/'docs/lanes/c3/ROBUSTNESS_AUDIT.md').write_text('\n'.join(lines)+'\n')
    proof.update(source_hashes_checked=manifest['source_hashes'], vectors=8,
        all_loo_lower_positive=True, all_recorded_adverse_deletion_lower_positive=True,
        full_composite_win_robustness=False, perceptual_noise_floor_established=False,
        dependence_scope=result['clustered_bootstrap'], design_power_scope=result['limitations'][2])
    (ROOT/'outputs/lanes/c3/provenance/robustness_verified.json').write_text(json.dumps(proof, indent=2)+'\n')
    print(json.dumps(proof))


if __name__ == '__main__':
    main()
