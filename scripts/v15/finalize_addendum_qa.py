"""Seal the independently checked addendum and preserve the v14 delivery."""
from common import *
import csv
from pypdf import PdfReader


def main():
    ctx = launch('addendum-qa-finalize', 'scripts/v15/finalize_addendum_qa.py', device='local-audit')
    dest = DOCS/'monday_addendum'
    qa = read(dest/'QA_NUMBERS_VERIFIED.json')
    claims = read(dest/'QA_NUMBERS.json')
    rendered = read(OUT/'monday-addendum-pdf-receipt.json')
    for pin in [qa['source'], qa['claims_manifest'], rendered['source'], rendered['pdf']]:
        assert sha(pin['path']) == pin['sha256']
    assert qa['status'] == 'PASS' and not qa['uncovered_numeric_tokens']
    reader = PdfReader(rendered['pdf']['path'])
    assert len(reader.pages) == 2
    text = '\n'.join(page.extract_text() for page in reader.pages)
    assert all(row['rendered'] in text for row in claims['claims'])
    images = sorted((OUT/'local-only/addendum-visual-review').glob('page-*.png'))
    assert len(images) == 2
    protected = subprocess.check_output(['git','ls-tree','-r','--name-only','6f1df45',
        'docs/v14/monday','output/pdf/sc203_monday_v14_final.pdf'],text=True).splitlines()
    preservation = []
    for path in protected:
        old = hashlib.sha256(subprocess.check_output(['git','show','6f1df45:'+path])).hexdigest()
        actual = sha(path)
        assert old == actual, path
        preservation.append({'path':path,'expected_sha256':old,'sha256':actual,'pass':True})
    statsroot = OUT/'statistics-second-t4-complete'
    report = (DOCS/'SECOND_MODEL.md').read_text()
    with (statsroot/'summary.csv').open() as stream:
        summary = list(csv.DictReader(stream))
    with (statsroot/'noop.csv').open() as stream:
        noop = list(csv.DictReader(stream))
    checks = []
    for method in ['Copy','SonicMaster','Loudness_DSP','Apollo_T4']:
        row = {r['metric']:float(r['mean']) for r in summary if r['method']==method}
        prefix = '| '+method+' | '+' | '.join(format(row[k],'.6f') for k in ['mel_ssim','mr_stft','lsd','si_sdr','pq'])+' |'
        assert prefix in report
        checks.append({'kind':'second_model_metrics','method':method,'pass':True})
    for row in noop:
        if row['method'] not in ['Loudness_DSP','Apollo_T4']:
            continue
        line = '| '+row['method']+' | '+row['metric']+' | '+row['copy_wins']+'/'+row['sources']+' | '+format(float(row['copy_favorable_delta']),'+.6g')+' | ['+format(float(row['ci_low']),'+.6g')+', '+format(float(row['ci_high']),'+.6g')+'] |'
        assert line in report
        checks.append({'kind':'second_model_noop','method':row['method'],'metric':row['metric'],'pass':True})
    pilot = read(OUT/'second-model/results/Apollo-1070672_deg2.json')
    assert format(pilot['wall_s'],'.6f').replace('.',',') in report
    gates = read(statsroot/'result.json')['details']['locked_improvement_gate_descriptive']
    assert not any(value for refs in gates.values() for value in refs.values())
    inputs = [dest/'ADDENDUM.md',dest/'QA_NUMBERS.json',dest/'QA_NUMBERS_VERIFIED.json',
        OUT/'reports-checkpoint2/budget.json',statsroot/'summary.csv',statsroot/'noop.csv',statsroot/'result.json',
        OUT/'clap-v2/statistics/summary.csv',OUT/'statistics-band/summary.csv',
        OUT/'listening/delivery-qa.json',OUT/'listening/operator-package/result.json',DOCS/'SECOND_MODEL.md']
    result = {'utc':now(),'status':'PASS','scope':'Separate v15 Monday addendum; not Final Z',
        'numeric_claims_verified':len(qa['checks']),'all_numeric_claims_present_in_pdf':True,
        'pdf_pages':len(reader.pages),'pdf':rendered['pdf'],'source':artifact(dest/'ADDENDUM.md'),
        'visual_review':{'status':'PASS','reviewer':'assistant visual inspection of both rendered pages',
            'pages':[artifact(path) for path in images],
            'checks':['Vietnamese glyphs intact','tables and text within margins','no clipping or overlap','headers and page numbers readable']},
        'second_model_report_checks':checks,'v14_preservation':preservation,
        'sources':[artifact(path) for path in inputs],'final_z':False,'push_receipt_pending':True}
    put(dest/'QA_CHECK.json',result)
    record(ctx,'v15_addendum_qa',[dest/'QA_CHECK.json'])
    print(json.dumps({'status':'PASS','numeric_claims':len(qa['checks']),'pages':len(reader.pages),'v14_files_preserved':len(protected)}))


if __name__ == '__main__':
    main()
