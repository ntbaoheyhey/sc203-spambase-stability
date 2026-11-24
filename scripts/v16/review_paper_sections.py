"""Check draft numbers/provenance; record the accompanying semantic source review.

This is a document audit, not a scientific gate, new metric or method selection.
"""
from common import *
import csv


def main():
    ctx = launch('paper-sections-review', __file__, device='local-document-audit',
        parameters=dict(new_methods_scored=False, gates_changed=False,
                        scope='Three paper sections and evidence; no efficacy approval'))
    dest = OUT/'paper-sections-review'; dest.mkdir()
    root = Path('paper/v16')
    paths = [root/n for n in ['METHOD_B1.md','FIDELITY_BUDGET.md','RELATED_WORK.md']]
    texts = {p.stem:p.read_text() for p in paths}
    inputs = [OUT/'baseline-reports/fidelity_budget.json',
        OUT/'baseline-analysis/scalar_bootstrap.csv', OUT/'step0-summary/result.json',
        OUT/'research-final/result.json', OUT/'b1-synthetic-controls/result.json',
        DOCS/'PREREG_v16_B1.md', DOCS/'PREREG_v16_B1_SUPPORT_AMENDMENT.md',
        DOCS/'LIT_REVIEW_v16.md', DOCS/'LIT_READING_NOTES.md',
        DOCS/'NOVELTY_AND_DIRECTION_DECISION.md']
    put(dest/'intent.json', dict(utc=now(),sections=[artifact(p) for p in paths],
        inputs=[artifact(p) for p in inputs], scope=ctx['parameters']))
    checks=[]
    def check(name, ok, evidence):
        checks.append(dict(name=name,passed=bool(ok),evidence=evidence))
    budget=read(inputs[0]); by_group={r['group']:r['values'] for r in budget['groups']}
    section=texts['FIDELITY_BUDGET']
    check('all_registered_groups_retained',len(by_group)==23 and budget['B1_scored'] is False,str(inputs[0]))
    for group in ['All','Single','Double','Triple']:
        row=by_group[group]
        rendered=[f'{row[b]["mean"]:.4f}' for b in ['input','vae','sonicmaster']]
        for contrast in ['codec_V_minus_X','restoration_S_minus_V']:
            rendered += [f'{row[contrast][k]:+.4f}' for k in ['mean','ci_low','ci_high']]
        check('budget_'+group,all(v in section for v in rendered),str(inputs[0]))
    scalars=list(csv.DictReader(inputs[1].open()))
    for metric in ['ssim','pq','kl_x1000']:
        row=next(r for r in scalars if r['subset']=='All' and r['branch']=='sonicmaster' and r['metric']==metric)
        check('baseline_'+metric,all(f'{float(row[k]):.4f}' in section for k in ['mean','ci_low','ci_high']),str(inputs[1]))
    mechanism=read(inputs[2])['mechanism']
    for name,keys in [('sonicmaster_vae',['mean']),('sonicmaster_input',['mean']),('sv_minus_sx',['mean','ci_low','ci_high'])]:
        check('mechanism_'+name,all(f'{mechanism[name][k]:.6f}' in section for k in keys),str(inputs[2]))
    synth=read(inputs[4]);check('synthetic_scope',synth['passed']==63 and synth['total']==63 and not synth['realdata_scored'],str(inputs[4]))
    research=read(inputs[3]);check('inherited_reading_gate',research['new_count']==15 and research['recent_first_preprint_count']==11,str(inputs[3]))
    for item in research['sources']:
        for kind in ['text','pdf']:
            pin=item[kind]
            check('source_hash_'+item['id']+'_'+kind,sha(pin['path'])==pin['sha256'],pin['path'])
    prior_review=inputs[7].read_text()
    cites=set(re.findall(r'https://arxiv.org/abs/(\d{4}\.\d{4,5})',texts['RELATED_WORK']))
    check('citations_in_reading_record',len(cites)==15 and all(c in prior_review for c in cites),str(inputs[7]))
    check('foundational_selective_reading_disclosed','full-reading status UNVERIFIED' in texts['RELATED_WORK'],str(paths[2]))
    for p in paths:
        t=p.read_text()
        check('portable_'+p.stem,('/'+'Users'+'/') not in t,str(p))
        check('status_present_'+p.stem,'Status:' in t,str(p))
    # Manual semantic review by the authoring agent, recorded separately from
    # machine checks. It is not an independent external or second-agent review.
    manual={
      'METHOD_B1':[
        'Equations checked against b1_transfer.py and the preregistration; per-channel epsilon, floor, clamp, phase and export match.',
        'Multiplicative/additive derivations are explicitly assumptions; no inference from spectral similarity to identical error.',
        'Common support and zero-bin/consistency limits disclosed; no target-based alignment or selection.',
        'Seven win criteria summarized with authoritative prereg link; blocked test is not called a negative method result.'],
      'FIDELITY_BUDGET':[
        'Every displayed budget number and baseline CI checked against existing receipts; per-type table linked in full.',
        'Metric telescoping separated from causal attribution; overlapping labels and original support disclosed.',
        'FAD extrapolation and pipeline/device comparison limitations retained; no B1 recovery fabricated.'],
      'RELATED_WORK':[
        'Claims checked against full-text reading notes and archived primary-source passages for masks, codec training, input replacement and FAD.',
        'Directions of mask/generator use distinguished; no claim of first invention from finite review.',
        'Normalization, latent compatibility, capacity confounds and missing restoration evaluation retained.',
        'Blau-Michaeli selective-reading status explicit; reused sources not counted as new; no method win claimed.']}
    status='PASS' if all(c['passed'] for c in checks) else 'FAIL'
    result=dict(utc=now(),status=status,scope='Document/evidence consistency only; not method efficacy or gate clearance',
        checks=checks,manual_review=manual,reviewer='authoring agent; not independent external review',
        sections=[dict(**artifact(p),status=status,review_checks=manual[p.stem]) for p in paths],
        input_hashes=[artifact(p) for p in inputs],new_methods_scored=False,gates_changed=False)
    put(dest/'result.json',result)
    if status=='PASS':put(root/'review.json',result)
    record(ctx,'v16_paper_sections_review',[dest/'intent.json',dest/'result.json',*paths],status=status)
    print(json.dumps(dict(status=status,checks=len(checks),passed=sum(c['passed'] for c in checks),
        failures=[c['name'] for c in checks if not c['passed']])))
    assert status=='PASS'


if __name__=='__main__':main()
