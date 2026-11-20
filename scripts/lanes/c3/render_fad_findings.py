"""Render confirmed FAD point discrepancies from remote evidence only."""
import json
from guard_c3 import ROOT,guard
from render_followups import verified


def main():
    guard();findings=[]
    lines=['# C3 findings','',
        'The three point discrepancies below exceed the frozen relative tolerance and have independent third-calculation confirmation. They are MINOR numerical discrepancies: all four tested FAD confidence intervals match within MC tolerance and their independently calculated NI upper checks pass. No original verdict was changed.','']
    for number,(study,mode) in enumerate([('k1','raw'),('h1','raw'),('h1','aligned')],7):
        original,op=verified('c3-fad-'+study+'-'+mode+'-r1')
        third,tp=verified('c3-fad-third-'+study+'-'+mode+'-r1')
        c=original['comparisons'][0];t=third['comparisons'][0]
        assert c['point_status']=='MISMATCH' and t['third_matches_c3'] and not t['third_matches_c1']
        cutoff=verified('c3-fad-cutoff-'+study+'-'+mode+'-r1')
        finding=dict(inbox_id='C3-'+str(number).zfill(3),finding_id='C3-FAD-'+study+'-'+mode,
            severity='MINOR',status='MISMATCH',study=study,mode=mode,
            c3_point=c['mean'],c1_point=c['expected_mean'],absolute_difference=c['point_abs_difference'],
            point_tolerance='1e-9 relative, no added absolute tolerance',
            third_point=t['third_mean'],third_matches_c3=t['third_matches_c3'],third_matches_c1=t['third_matches_c1'],
            ci_status=c['ci_status'],ni_upper_pass=c['ni_upper_pass'],original=op,third=tp,
            diagnosis='Observed pinned eigenvalue-cutoff reproduction '+('matches C1' if cutoff and all(x['cutoff_matches_c1'] for x in cutoff[0]['comparisons']) else 'pending; cause not yet established for this mode'),
            cutoff_evidence=None if cutoff is None else cutoff[1],verdict_changed=False)
        findings.append(finding)
        lines += [f"## {finding['finding_id']} — MINOR — inbox {finding['inbox_id']}",
            f"C3 SVD point {c['mean']:.17g}; C1 point {c['expected_mean']:.17g}; absolute difference {c['point_abs_difference']:.17g}.",
            f"Third covariance point {t['third_mean']:.17g}; matches C3={t['third_matches_c3']}, matches C1={t['third_matches_c1']} under the unchanged1e-9 relative tolerance.",
            f"CI status {c['ci_status']}; independent NI upper pass={c['ni_upper_pass']}. {finding['diagnosis']}.",
            'Scope: point reproducibility/estimator description, not a demonstrated gate failure or evidence of scientific misconduct.',
            f"Evidence: {op['result_path']} SHA256 {op['result_sha256']}; {tp['result_path']} SHA256 {tp['result_sha256']}.",
            'Requested owner action: describe the numerical cutoff and reconcile displayed/machine point claims; retain locked evidence and record any correction as a deviation.','']
    (ROOT/'docs/lanes/c3/FINDINGS.md').write_text('\n'.join(lines)+'\n')
    (ROOT/'outputs/lanes/c3/provenance/fad_findings.json').write_text(json.dumps(dict(findings=findings,scientific_recomputation=False),indent=2)+'\n')
    print(json.dumps(dict(findings=len(findings))))


if __name__=='__main__':main()
