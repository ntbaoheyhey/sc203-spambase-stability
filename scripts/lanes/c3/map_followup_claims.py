"""Map FAD/test60 report semantics to hash-verified remote calculations."""
import csv
import hashlib
import json
import re
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    ledger=ROOT/'docs/lanes/c3/CLAIMS_LEDGER.csv'
    with ledger.open() as f:
        reader=csv.DictReader(f); fields=reader.fieldnames; records=list(reader)
    by_line={}
    for row in records:
        by_line.setdefault((row['source_file'],int(row['source_line'])),[]).append(row)
    updated=[]
    def bind(source,line,bindings):
        occurrences=by_line[(source,line)]
        assert len(occurrences)==len(bindings),(source,line,len(occurrences),len(bindings))
        for row,(value,pointer,status,receipt) in zip(occurrences,bindings):
            text=row['value'].replace('−','-').lstrip('+').replace(',','.')
            precision=len(text.split('.')[1]) if '.' in text else 0
            assert format(value,f'.{precision}f')==text,(source,line,text,value)
            row.update(status=status,evidence_file=receipt['result_path'],expected_sha256=receipt['result_sha256'],
                       evidence_pointer=pointer,claim_type='semantic_report_row_independently_checked',
                       notes='Explicit study/contrast/mode mapping and displayed rounding. MISMATCH retains the locked machine tolerance; no local scientific recomputation.')
            updated.append(row['claim_id'])
    for study,source,prefix in [('k1','docs/v28/K1PLUS_SCALE_VERDICT.md','| whole / cohort FAD |'),
                                 ('h1','docs/v30/H1_REPORT.md','| Whole FAD |')]:
        section=''
        for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
            if text.startswith('## '):section=text
            if not text.startswith(prefix) or (study=='h1' and 'K1+ nominal' in section):continue
            bindings=[]
            for mode in ['raw','aligned']:
                result,receipt=verified('c3-fad-'+study+'-'+mode+'-r1')
                assert len(result['comparisons'])==1
                c=result['comparisons'][0]
                bindings.append((c['expected_mean'],'/comparisons/0/expected_mean',c['point_status'],receipt))
                for i,value in enumerate(c['expected_ci95']):
                    bindings.append((value,'/comparisons/0/expected_ci95/'+str(i),c['ci_status'],receipt))
            bind(source,line,bindings)
    source='docs/v29/LOCALISATION_REPORT.md'
    result,receipt=verified('c3-test60-primary-r2')
    lookup={(c['model'],c['mode'],c['contrast']):(i,c) for i,c in enumerate(result['comparisons'])}
    assert len(lookup)==66
    for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
        match=re.match(r'\| (htdemucs|scnet_small|melband_kj) \| (raw|aligned) \|',text)
        if not match:continue
        cells=[x.strip() for x in text.strip('|').split('|')]
        model,mode=match.groups()
        contrasts=['A','B','F'] if len(cells)==5 else [cells[2]]
        bindings=[]
        for contrast in contrasts:
            i,c=lookup[(model,mode,contrast)]
            for key,value in [('mean',c['expected']['mean']),('ci95/0',c['expected']['ci95'][0]),
                              ('ci95/1',c['expected']['ci95'][1]),('n',c['expected']['n']),('expected_n',c['expected']['expected_n'])]:
                bindings.append((value,f'/comparisons/{i}/expected/{key}',c['status'],receipt))
        bind(source,line,bindings)
    with ledger.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(records)
    proof=dict(reviewed_claim_ids=updated,scientific_recomputation=False,
               source_documents={s:hashlib.sha256((ROOT/s).read_bytes()).hexdigest() for s in
                   ['docs/v28/K1PLUS_SCALE_VERDICT.md','docs/v30/H1_REPORT.md','docs/v29/LOCALISATION_REPORT.md']})
    (ROOT/'outputs/lanes/c3/provenance/followup_semantic_claims.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(dict(semantic_claims_updated=len(updated))))


if __name__=='__main__':main()
