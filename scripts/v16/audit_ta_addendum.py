"""Audit D1 against baseline receipts and the actually inspected page renders."""
from common import *
import csv
from pypdf import PdfReader


def main():
    ctx=launch('ta-addendum-d1-review-v3',__file__,parameters={
        'new_methods_scored':False,'pages_visually_inspected':[1,2,3,4],
        'visual_observations':'All final v2 pages legible; no clipped table, missing glyph, overlap or unexpected page break observed.'})
    dest=OUT/'ta-addendum-d1-v2'
    md=DOCS/'TA_ADDENDUM_DIRECTION_B.md'; pdf=DOCS/'TA_ADDENDUM_DIRECTION_B.pdf'
    text=md.read_text(); reader=PdfReader(pdf); checks=[]
    rows=list(csv.DictReader((OUT/'baseline-analysis/scalar_bootstrap.csv').open()))
    for metric in ['ssim','kl_x1000','pq']:
        r=next(r for r in rows if r['subset']=='All' and r['branch']=='sonicmaster' and r['metric']==metric)
        for key in ['mean','ci_low','ci_high']:
            value=f"{float(r[key]):.4f}"
            checks.append(dict(kind='baseline_source_value',metric=metric,key=key,rendered=value,passed=value in text))
    dev=list(csv.DictReader((OUT/'baseline-analysis/device_summary.csv').open()))
    for metric in ['ssim','kl_x1000','pq']:
        r=next(r for r in dev if r['branch']=='sonicmaster' and r['metric']==metric)
        # The same source rows are retained alongside the assertion for review.
        values=[f"{float(r[k]):+.7f}" for k in ['mean','ci_low','ci_high']]
        checks.append(dict(kind='deviation_source',metric=metric,source_row=r,
            expected_rendered=values,passed=all(v in text for v in values)))
    checks.extend([
        dict(kind='four_pages',passed=len(reader.pages)==4),
        dict(kind='no_B1_score_claim',passed='CHƯA CHẤM' in text and 'chưa có bằng chứng B1 tốt hơn' in text),
        dict(kind='test_hygiene',passed='P1-full329 chỉ mô tả/thăm dò' in text and 'official-val' in text),
        dict(kind='novelty_threshold_failure',passed='chưa đạt ngưỡng 15/21' in text),
        dict(kind='venue_deadline_honest',passed='UNVERIFIED / chưa công bố' in text and 'đã đóng' in text),
        dict(kind='no_local_home_paths',passed=('/'+'Users'+'/' not in text)),
        dict(kind='v2_superscript_glyph_fix',passed=('10⁻' not in text and '1e-8' in text and '1e-6' in text)),
        dict(kind='not_final_z',passed='Chưa phải Final Z' in text),
    ])
    # Every final page was displayed and inspected in the active chat.
    renders=[dest/'render'/f'page-{n}.png' for n in range(1,5)]
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        checks=checks,documents=[artifact(md),artifact(pdf)],
        visual_review=dict(status='PASS',pages=[artifact(p) for p in renders],
            reviewer='Codex visual inspection',observations=ctx['parameters']['visual_observations']),
        limitations=['Receipt audit and visual QA are not scientific approval of a B1 method.',
            'First rendering FAIL preserved in ta-addendum-d1/visual-review.json.'])
    put(dest/'review-v3.json',result)
    record(ctx,'v16_ta_addendum_d1_review_v3',[dest/'review-v3.json',md,pdf,*renders],status=result['status'])
    assert result['status']=='PASS'
    print(json.dumps(dict(status=result['status'],checks=len(checks),pages=4)))


if __name__=='__main__':main()
