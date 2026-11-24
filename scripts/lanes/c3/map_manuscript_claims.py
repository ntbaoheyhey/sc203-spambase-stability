"""Bind reviewed manuscript statements to specific saved Kaggle comparisons."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import re
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    studies={name:verified(job) for name,job in {
        'primary':'c3-primary-r1','h3':'c3-secondary-h3-r1','h4':'c3-secondary-h4-r1',
        'fad_h1_raw':'c3-fad-h1-raw-r1'}.items()}
    path=ROOT/'docs/lanes/c3/CLAIMS_LEDGER.csv'
    with path.open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
    by_line=defaultdict(list)
    for row in rows:by_line[(row['source_file'],int(row['source_line']))].append(row)
    updates=[]

    def primary(study,contrast,metric):
        r,p=studies['primary']
        i,c=next((i,c) for i,c in enumerate(r[study]['comparisons']) if
            (c['mode'],c['contrast'],c['region'],c['metric'])==('raw',contrast,'tail',metric))
        return [(c['expected'][key] if index is None else c['expected'][key][index],
                 f'/{study}/comparisons/{i}/expected/{key}'+('' if index is None else '/'+str(index)),c['status'],p)
                for key,index in [('mean',None),('ci95',0),('ci95',1)]]

    def secondary(study,metric,selector,interval='ci95'):
        r,p=studies[study]
        i,c=next((i,c) for i,c in enumerate(r['comparisons']) if c['mode']=='raw' and c['metric']==metric and c['region']=='tail'
                 and all(c[k]==v for k,v in selector.items()))
        return [(c['expected_mean'],f'/comparisons/{i}/expected_mean','MATCH_INDEPENDENT',p)]+[
            (v,f'/comparisons/{i}/intervals/{interval}/expected/{j}',c['intervals'][interval]['status'],p)
            for j,v in enumerate(c['intervals'][interval]['expected'])]

    def bind(source,line,values,decimal_offset=0):
        decimals=[row for row in by_line[(source,line)] if re.fullmatch(r'[-+−]?\d+[.,]\d+',row['value'])]
        decimals=decimals[decimal_offset:]
        assert len(decimals)>=len(values),(source,line,len(decimals),len(values))
        for row,(value,pointer,status,proof) in zip(decimals,values):
            token=row['value'].replace('−','-').lstrip('+').replace(',','.')
            precision=len(token.split('.')[1])
            assert format(value,f'.{precision}f')==token,(source,line,token,value)
            row.update(evidence_file=proof['result_path'],expected_sha256=proof['result_sha256'],
                evidence_pointer=pointer,status=status,claim_type='manuscript_semantic_statement_checked',
                notes='Explicit study/contrast/raw-tail or adjusted-table binding; display rounding only on Mac; other numbers on this line are separate.')
            updates.append(row['claim_id'])

    sources=['docs/v29/PAPER_ABSTRACT_DRAFT.md','docs/v29/PAPER_DISCUSSION_DRAFT.md',
             'docs/v30/PAPER_RESULTS_v30.md','docs/v32/PAPER_READING_COPY.md']
    for source in sources:
        for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
            values=[]
            if 'K1+ tăng tail PQ+0,307' in text:
                values=primary('k1','S_on-S_off','pq')+primary('k1','S_on-S_off','visqol')
            elif 'Raw tail PQ tăng0,250546' in text:
                values=primary('h1','P5_minus_S_off','pq')+primary('h1','P5_minus_S_off','visqol')
                r,p=studies['fad_h1_raw'];c=r['comparisons'][0]
                values += [(c['expected_mean'],'/comparisons/0/expected_mean',c['point_status'],p)]
                # The independent FAD package stores the C1 interval separately.
                key=next(k for k in ['expected_ci95','expected_ci'] if k in c)
                values += [(v,f'/comparisons/0/{key}/{j}',c['ci_status'],p) for j,v in enumerate(c[key])]
            elif ('Contrast K1+ nominal−PR5 đã prereg' in text or 'Contrast mô tả K1+ nominal−PR5 có tail PQ' in text):
                values=primary('h1','S_on_minus_P5','pq')+primary('h1','S_on_minus_P5','visqol')
                if 'Runtime PR5−baseline là' in text:
                    r,p=studies['primary'];c=r['h1']['runtime']['P5_minus_S_off']
                    values += [(c['expected']['mean'],'/h1/runtime/P5_minus_S_off/expected/mean',c['status'],p)]
                    values += [(v,f'/h1/runtime/P5_minus_S_off/expected/ci95/{j}',c['status'],p) for j,v in enumerate(c['expected']['ci95'])]
            elif text.startswith('| AudioSR |') or text.startswith('| Resemble Enhance |'):
                model='audiosr' if text.startswith('| AudioSR |') else 'resemble'
                values=secondary('h3','pq',{'block':model})+secondary('h3','visqol',{'block':model})
            elif any(text.startswith('| '+c+' |') for c in ['P','C','I']):
                contrast=text.split('|')[1].strip()
                values=secondary('h4','pq',{'contrast':contrast},'ci_adjusted')+secondary('h4','visqol',{'contrast':contrast},'ci_adjusted')
            elif 'p Holm lần lượt' in text:
                r,p=studies['primary']
                for claim in ['K1+','K2','K5','K7a']:
                    i,c=next((i,c) for i,c in enumerate(r['h5']['rows']) if c['claim']==claim)
                    values.append((c['holm']['p_Holm'],f'/h5/rows/{i}/holm/p_Holm',c['family_comparison'],p))
            if values:bind(source,line,values,decimal_offset=1 if text.startswith('H1 phát hiện giới hạn') else 0)
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    receipt=dict(reviewed_claim_ids=updates,scientific_recomputation=False,
        source_documents={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in sources},
        status_counts=dict(Counter(row['status'] for row in rows)),inventory_occurrences=len(rows),
        scope='Selected explicit headline/negative-result/adjusted-interval/Holm manuscript statements; not wholesale manuscript certification')
    (ROOT/'outputs/lanes/c3/provenance/manuscript_semantic_claims.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(updated=len(updates),counts=receipt['status_counts'])))


if __name__=='__main__':main()
