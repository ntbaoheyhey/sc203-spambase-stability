"""Render remote H2-Q/H3/H4/H7 evidence and bind exact report semantics."""
from collections import Counter
import csv
import hashlib
import json
import re
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    studies={}
    for study in ['h2q','h3','h4','h7']:
        got=verified('c3-secondary-'+study+'-r1')
        assert got is not None,study
        result,proof=got
        assert result['compute_location']=='Kaggle' and not result['c1_analysis_imported']
        counts=dict(Counter(row['status'] for row in result['comparisons']))
        assert set(counts)<={'MATCH_INDEPENDENT','MATCH_WITHIN_MC'},(study,counts)
        if study in ['h2q','h3']:
            decision_checks=[v['scalar_gate_match'] for modes in result['decisions'].values() for v in modes.values()]
            assert all(decision_checks)
        elif study=='h4':
            assert result['verdict_match'] and all(v['match'] for v in result['decisions'].values())
        else:
            assert all(v['match'] for v in result['channel_rms_checks'])
            assert all(v['match'] for v in result['concordance'])
        proof.update(comparison_counts=counts,scope=result['limitation'],decisions=result['decisions'])
        if study=='h4':proof.update(independent_verdict=result['independent_verdict'],verdict_match=result['verdict_match'])
        if study=='h7':proof.update(channel_checks=len(result['channel_rms_checks']),concordance=result['concordance'])
        studies[study]=(result,proof)
    lines=['# C3 secondary aggregate verification','',
        'All numerical checks ran on Kaggle using prereg-derived C3 code committed before execution. All input and collected output hashes were rechecked locally. No C1 analysis imports or changed tolerances.',
        '', '| Study | Comparisons | Status counts |', '|---|---:|---|']
    for study,(result,proof) in studies.items():
        lines.append(f"| {study.upper()} | {len(result['comparisons'])} | {proof['comparison_counts']} |")
    lines += ['',
        'H3: both configured implementations remain NULL under the reproduced scalar rules. Resemble whole ViSQOL fails NI in raw and aligned modes. This does not establish equivalence or verify Apollo structural identity, FAD or runtime.',
        'H4: P, C and I remain UNRESOLVED; the adjusted intervals reproduce NO_RESOLVED_MECHANISM. No causal mechanism was established.',
        'H2-Q: all six lengths reproduce the scalar superiority and four scalar NI checks. The three longer lengths have tail superiority, but their full five-gate WIN requires independent FAD and is not certified here.',
        'H7: all channel-to-distance RMS checks and all twelve sign-concordance labels agree. This verifies aggregation of saved distances, not waveform-to-Zimtohrli metric scoring or human validity.',
        '', '## Evidence','']
    for study,(result,proof) in studies.items():
        lines.append(f"- {study.upper()}: {proof['result_path']}; SHA256 {proof['result_sha256']}; submission {proof['submission_commit']}.")
    (ROOT/'docs/lanes/c3/SECONDARY_VERIFICATION.md').write_text('\n'.join(lines)+'\n')
    (ROOT/'outputs/lanes/c3/provenance/secondary_verified.json').write_text(json.dumps(
        dict(studies={k:v[1] for k,v in studies.items()},waveform_metrics_recomputed=False,
             independent_fad=False,runtime_recomputed=False,structural_alias_verified=False),indent=2)+'\n')
    ledger=ROOT/'docs/lanes/c3/CLAIMS_LEDGER.csv'
    with ledger.open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;records=list(reader)
    by_line={}
    for row in records:by_line.setdefault((row['source_file'],int(row['source_line'])),[]).append(row)
    updated=[]

    def bindings(study,**selector):
        result,proof=studies[study]
        selected=[(i,c) for i,c in enumerate(result['comparisons']) if all(c.get(k)==v for k,v in selector.items())]
        assert len(selected)==1,(study,selector)
        i,c=selected[0]
        answer=[(c['expected_mean'],f'/comparisons/{i}/expected_mean','MATCH_INDEPENDENT',proof)]
        keys=['ci95','ci_adjusted'] if study=='h4' else ['ci95']
        for key in keys:
            ci=c['intervals'][key]
            for j,value in enumerate(ci['expected']):answer.append((value,f'/comparisons/{i}/intervals/{key}/expected/{j}',ci['status'],proof))
        return answer

    def bind(source,line,items,skip=0):
        occurrences=by_line[(source,line)][skip:skip+len(items)]
        assert len(occurrences)==len(items)
        for row,(value,pointer,status,proof) in zip(occurrences,items):
            token=row['value'].replace('−','-').lstrip('+').replace(',','.')
            precision=len(token.split('.')[1]) if '.' in token else 0
            assert format(value,f'.{precision}f')==token,(source,line,value,token)
            row.update(status=status,evidence_file=proof['result_path'],expected_sha256=proof['result_sha256'],
                       evidence_pointer=pointer,claim_type='semantic_report_row_independently_checked',
                       notes='Explicit study/arm/mode/region mapping to Kaggle result; local display rounding only. Excludes FAD/runtime/waveforms.')
            updated.append(row['claim_id'])

    documents=['docs/v30/'+s+'_REPORT.md' for s in ['H2','H3','H4','H7']]
    for source in documents:
        model=None
        for line,text in enumerate((ROOT/source).read_text().splitlines(),1):
            if text.startswith('## Resemble'):model='resemble'
            if text.startswith('## AudioSR'):model='audiosr'
            if not text.startswith('| '):continue
            cells=[v.strip() for v in text.strip('|').split('|')]
            match=re.fullmatch(r'(tail|whole) / (pq|visqol|mel_ssim|kl)',cells[0])
            if source.endswith('H3_REPORT.md') and match:
                assert model
                region,metric=match.groups();items=[]
                for mode in ['raw','aligned']:
                    items+=bindings('h3',block=model,mode=mode,region=region,metric=metric)
                assert len(by_line[(source,line)])==6
                bind(source,line,items)
            elif source.endswith('H4_REPORT.md') and cells[0] in ['raw','aligned']:
                assert len(by_line[(source,line)])==5
                bind(source,line,bindings('h4',mode=cells[0],contrast=cells[1],metric=cells[2],region='tail'))
            elif source.endswith('H7_REPORT.md') and cells[0] in ['K1+ nominal − baseline','PR5 − baseline','K1+ nominal − PR5']:
                contrast={'K1+ nominal − baseline':'S_on_minus_S_off','PR5 − baseline':'P5_minus_S_off','K1+ nominal − PR5':'S_on_minus_P5'}[cells[0]]
                assert len(by_line[(source,line)])==6
                bind(source,line,bindings('h7',contrast=contrast,region='whole')+bindings('h7',contrast=contrast,region='tail'))
            elif source.endswith('H2_REPORT.md') and len(cells)==5 and cells[0] in ['10','20','20.1','25','29.9','30']:
                assert len(by_line[(source,line)])==9
                bind(source,line,bindings('h2q',block=cells[0],mode='raw',region='tail',metric='pq')+
                     bindings('h2q',block=cells[0],mode='raw',region='tail',metric='visqol'),skip=1)
    assert len(updated)==186,len(updated)
    with ledger.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(records)
    proof=dict(reviewed_claim_ids=updated,scientific_recomputation=False,
               source_documents={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in documents})
    (ROOT/'outputs/lanes/c3/provenance/secondary_semantic_claims.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(json.dumps(dict(studies={s:p['comparison_counts'] for s,(_,p) in studies.items()},semantic_values=len(updated))))


if __name__=='__main__':main()
