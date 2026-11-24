"""Hash validation and rendering of already computed Kaggle follow-up results."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT, guard


def verified(name):
    folder=ROOT/'outputs/lanes/c3/jobs'/name
    if not folder.exists():return None
    m=json.loads((folder/'manifest.json').read_text())
    if m['status']!='COMPLETE' or not m.get('end_utc'):return None
    assert m['private_verified']
    for p in m['inputs']:
        assert hashlib.sha256((ROOT/p['ref']).read_bytes()).hexdigest()==p['sha256'],p['ref']
    for p in m['outputs']:
        assert hashlib.sha256((ROOT/p['path']).read_bytes()).hexdigest()==p['sha256'],p['path']
    ref=(folder/'collected'/m['result_path']).relative_to(ROOT).as_posix()
    raw=(ROOT/ref).read_bytes()
    return json.loads(raw),dict(job=name,kernel_ref=m['kernel_ref'],submission_commit=m['submission_commit'],
        result_path=ref,result_sha256=hashlib.sha256(raw).hexdigest(),checked_inputs=len(m['inputs']),
        checked_outputs=m['outputs'],science_executed_locally=False)


def main():
    guard();receipts=[]
    report=['# C3 independent FAD verification','',
        'Computed on Kaggle from losslessly transported whole-source embeddings. No waveform rescoring is claimed.',
        'The relative point tolerance and 20-run MC tolerance in CLEAN_ROOM.md are unchanged.',
        'H1 covers P5 minus S_off only. Outside-tolerance points require the third calculation before a FINDING.',
        '', '| Study / mode | Point status | C3 point | C1 point | CI status | NI upper pass |',
        '|---|---|---:|---:|---|---|']
    for study in ['k1','h1']:
        for mode in ['raw','aligned']:
            got=verified('c3-fad-'+study+'-'+mode+'-r1')
            if got is None:continue
            r,receipt=got;receipts.append(receipt)
            for c in r['comparisons']:
                report.append(f"| {study}/{mode} | {c['point_status']} | {c['mean']:.17g} | {c['expected_mean']:.17g} | {c['ci_status']} | {c['ni_upper_pass']} |")
    report+=['','## Third minimal covariance calculation','']
    for study,mode in [('h1','raw'),('h1','aligned'),('k1','raw')]:
        got=verified('c3-fad-third-'+study+'-'+mode+'-r1')
        if got is None:
            report.append(study+'/'+mode+': pending.');continue
        r,receipt=got;receipts.append(receipt)
        for c in r['comparisons']:
            report.append(f"{study}/{mode}: third point {c['third_mean']:.17g}; matches C3 SVD={c['third_matches_c3']}; matches C1 point={c['third_matches_c1']}; absolute C1 difference={c['absolute_delta_from_c1']:.17g}.")
    report+=['','## Observed numerical-cutoff diagnosis','',
        'These jobs reproduce the observed C1 cutoff after the independent code was pushed. They are not independent statistical evidence.']
    for study,mode in [('h1','raw'),('h1','aligned'),('k1','raw')]:
        got=verified('c3-fad-cutoff-'+study+'-'+mode+'-r1')
        if got is None:
            report.append(study+'/'+mode+': pending.');continue
        r,receipt=got;receipts.append(receipt)
        assert r['independent_statistical_evidence'] is False
        for c in r['comparisons']:
            report.append(f"{study}/{mode}: observed-cutoff point {c['cutoff_delta']:.17g}; matches C1={c['cutoff_matches_c1']}; absolute difference={c['absolute_delta_from_c1']:.17g}.")
    report+=['','The original C1 FAD estimator applies an eigenvalue cutoff. Mathematical-formula agreement and reproduction of that pinned numerical cutoff are separate checks. No original verdict has been changed.','', '## Hash-verified evidence','']
    report += [f"- {x['result_path']}; SHA256 {x['result_sha256']}; source commit {x['submission_commit']}." for x in receipts]
    (ROOT/'docs/lanes/c3/FAD_VERIFICATION.md').write_text('\n'.join(report)+'\n')
    (ROOT/'outputs/lanes/c3/provenance/fad_verified.json').write_text(json.dumps(dict(results=receipts,
        waveform_metrics_recomputed=False,full_h1_fad_contrasts_verified=False,locked_tolerance_changed=False),indent=2)+'\n')
    got=verified('c3-test60-primary-r2')
    if got:
        r,receipt=got;counts=dict(Counter(c['status'] for c in r['comparisons']))
        receipt.update(counts=counts,gates_match=r['gates_match'],verdict_match=r['verdict_match'],
                       all_floor_checks=all(c['match'] for c in r['floor_checks']),
                       all_loss_checks=all(c['match'] for c in r['loss_checks']),secondary_tables_verified=False)
        lines=['# C3 released test60 primary verification','',
            'Authorization: C1-006 VERDICT only; no tuning or official-test extension.',
            f"Kaggle ref: {receipt['kernel_ref']}; source commit {receipt['submission_commit']}.",
            f"Result: {receipt['result_path']}; SHA256 {receipt['result_sha256']}.",
            f"All60 source identities checked; primary vocal n={r['primary_vocal_n']}; comparison counts: {counts}.",
            f"Floor arithmetic: {receipt['all_floor_checks']}; loss arithmetic: {receipt['all_loss_checks']}.",
            f"Gate match: {r['gates_match']}; operational verdict/subreason match: {r['verdict_match']}.",
            f"Recomputed: {r['independent_operational_verdict']} / {r['subreason']}.",
            '', 'Secondary subgroup/no-vocal/head-tail tables and waveform metrics remain unverified.',
            'This is an operational pseudo-stem result, not causal attribution, equivalence or a human perceptual validation.']
        (ROOT/'docs/lanes/c3/TEST60_VERIFICATION.md').write_text('\n'.join(lines)+'\n')
        (ROOT/'outputs/lanes/c3/provenance/test60_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(fad_results_rendered=len(receipts),test60_result_rendered=got is not None)))


if __name__=='__main__':main()
