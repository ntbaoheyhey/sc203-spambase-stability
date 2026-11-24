"""Recheck draft bindings and accurately record the read-only review command."""
from common import *
import csv


def main():
    ctx=launch('paper-draft-v1-review-corrected','scripts/v15/audit_paper_draft_v1.py',device='local-audit')
    p=Path('paper/v15/draft-v1/evidence.json');e=read(p)
    assert sha(e['manuscript']['path'])==e['manuscript']['sha256']
    for binding in e['numeric_bindings']:
        if binding['kind']=='csv':
            rows=list(csv.DictReader(Path(binding['source']).open()))
            found=[r for r in rows if all(r[k]==v for k,v in binding['selector'].items())]
            assert len(found)==1
            raw=found[0][binding['field']]
        else:
            raw=read(binding['source'])
            for key in binding['pointer']:raw=raw[key]
        fmt=binding['format']
        display=str(raw) if fmt is None else (str(int(raw)) if fmt=='d' else format(float(raw),fmt))
        assert display==binding['display']
    for pin in e['inputs']:assert sha(pin['path'])==pin['sha256']
    result=Path('paper/v15/draft-v1/review-v2.json')
    put(result,{'utc':now(),'pages_reviewed_by_agent':[1,2,3,4,5,6],'visual_layout':'PASS',
        'numeric_bindings_checked':len(e['numeric_bindings']),'numeric_bindings_status':'PASS',
        'content_status':'NEEDS_REVISION','deliver_as_current':False,
        'issues':[{'page':2,'issue':'R2 paragraph retains stale missing-authorization language; replace in a new version with current receipt-backed status.'}],
        'prior_review':artifact('paper/v15/draft-v1/review.json'),
        'provenance_correction':'Prior read-only audit ran inline but its launch declared build_paper_draft.py. No draft rebuild or inference occurred. This actual standalone audit rechecks all bindings and records its own script SHA.',
        'pdf':artifact('output/pdf/sc203_paper_v15_draft_v1.pdf'),'evidence':artifact(p)})
    record(ctx,'v15_paper_draft_v1_review_corrected',[result],status='needs_revision',
           supersedes='v15_paper_draft_v1_review',
           superseded_artifacts=[artifact(OUT/'paper-draft-v1-review-launch.json'),artifact('paper/v15/draft-v1/review.json')])
    print(json.dumps({'visual':'PASS','numeric_bindings':len(e['numeric_bindings']),'content':'NEEDS_REVISION','provenance':'corrected'}))


if __name__=='__main__':main()
