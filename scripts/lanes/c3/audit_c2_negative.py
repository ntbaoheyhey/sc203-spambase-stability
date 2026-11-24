"""C2 pinned document/hash/identity audit. No scientific calculation."""
from collections import Counter
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
from guard_c3 import ROOT,guard
from render_followups import verified

C2='c65619341a20f6bd1dffd387250acb227ec6fc88'
PREREG='3e9226296718fe2bfca42ed3be90e636d5daee23'
COHORT='29abee26123fb19bb0c621e3db27d7ba922b8639'
pins=[]


def read(ref,commit=C2,expected=None):
    raw=subprocess.check_output(['git','show',commit+':'+ref],cwd=ROOT)
    digest=hashlib.sha256(raw).hexdigest()
    if expected is not None:assert digest==expected,(commit,ref)
    pins.append(dict(commit=commit,path=ref,sha256=digest))
    return raw


def load(ref,commit=C2,expected=None):
    return json.loads(read(ref,commit,expected))


def main():
    guard()
    prereg_ref='docs/lanes/c2/PREREG_METHOD_B.md'
    prereg=read(prereg_ref,PREREG,'23d4db8d42014c50d66e373fd49cbe7b7793b5f67c8fcc5eeae512ce34acb89b')
    assert prereg==read(prereg_ref)
    assert b'| SEPARATOR_FLOOR_TOO_HIGH, every subreason | N |' in prereg
    report_ref='docs/lanes/c2/NEGATIVE_REPORT.md'
    report=read(report_ref,expected='602634284f70af2a7e9f7cf28850a1fd5b43e0c58bb15d8f90eb154581a8c6b3').decode()
    push=load('outputs/lanes/c2/prereg_push_receipt.json')
    delivery=load('outputs/lanes/c2/verdict_delivery_receipt.json')
    receipt=load('outputs/lanes/c2/negative_report_receipt.json')
    disposition=load('outputs/lanes/c2/method_disposition.json')
    assert push['prereg_commit']==push['remote_head']==PREREG==delivery['prereg_commit']
    assert delivery['message_sha256']==hashlib.sha256(delivery['message'].encode()).hexdigest()
    inbox=(Path.home()/'Documents/ChatGPT/sc203-lanes/INBOX_C2.md').read_text()
    assert delivery['message'].strip() in inbox
    received=re.match(r'## (\S+) FROM C1 TO C2 ID C1-012 TYPE VERDICT',delivery['message']).group(1)
    times=[push['observed_utc'],received,delivery['first_opened_utc']]
    assert all(datetime.fromisoformat(a)<datetime.fromisoformat(b) for a,b in zip(times,times[1:]))
    assert disposition['branch']=='N' and not disposition['method_science_admitted'] and not disposition['confirm_admitted']
    read(disposition['source_receipt'],expected=disposition['source_receipt_sha256'])
    assert disposition['report_sha256']==receipt['report_sha256']==hashlib.sha256(report.encode()).hexdigest()
    for ref,digest in receipt['source_pins'].items():read(ref,receipt['c1_commit'],digest)
    original=load('outputs/v25/jobs/v29-test-aggregate-r1/collected/v29-localisation-aggregate/result.json',receipt['c1_commit'])
    assert receipt['primary_summaries_copied']==original['primary']
    assert receipt['gates_copied']==original['gates']
    independent,proof=verified('c3-test60-primary-r2')
    assert independent['verdict_match'] and independent['gates_match']
    assert (receipt['verdict'],receipt['subreason'])==(independent['independent_operational_verdict'],independent['subreason'])
    lookup={(r['model'],r['mode'],r['contrast']):r for r in independent['comparisons']}
    table_checks=[]
    for line,text in enumerate(report.splitlines(),1):
        match=re.match(r'\| (htdemucs|scnet_small|melband_kj) \| (raw|aligned) \|',text)
        if not match:continue
        model,mode=match.groups();cells=[x.strip() for x in text.strip('|').split('|')]
        for contrast,cell in zip(['A_minus_F','B_minus_F','A_minus_B'],cells[2:]):
            row=lookup[(model,mode,contrast)]
            assert row['status']=='MATCH_INDEPENDENT'
            values=[row['expected']['mean'],*row['expected']['ci95']]
            assert re.findall(r'-?\d+\.\d+',cell)==[f'{v:.6f}' for v in values]
            table_checks.append(dict(line=line,model=model,mode=mode,contrast=contrast,status='MATCH_INDEPENDENT',evidence=proof['result_path']))
    assert len(table_checks)==18
    cohorts={};all_ids=set()
    lock=load('outputs/lanes/c2/cohorts/lock.json')
    for name,expected_n in [('dev',144),('confirm',240)]:
        ref='outputs/lanes/c2/cohorts/'+name+'.json'
        raw=read(ref);assert raw==read(ref,COHORT)
        digest=hashlib.sha256(raw).hexdigest();assert digest in prereg.decode()
        data=json.loads(raw);ids=[str(row['source_id']) for row in data['items']]
        assert len(ids)==len(set(ids))==expected_n
        assert not set(ids)&all_ids and not set(ids)&set(lock['excluded_source_ids'])
        assert all(row['inner_split']=='train' for row in data['items'])
        all_ids.update(ids)
        cohorts[name]=dict(sha256=digest,n=len(ids),unchanged_since_cohort_commit=True,
            checkpoint_training_exposure=data['checkpoint_training_exposure'],
            artist_album_independence=data['artist_album_independence'],waveform_hash_status=data['waveform_hash_status'])
    jobs=[]
    inventory_paths=set()
    for item in receipt['job_inventory']:
        manifest=load(item['path'],expected=item['sha256'])
        meta=load(str(Path(item['path']).with_name('kernel-metadata.json')))
        assert manifest['status']=='COMPLETE' and not meta['enable_gpu']
        for output in manifest['outputs']:read(output['path'],expected=output['sha256'])
        inventory_paths.add(item['path']);jobs.append({k:item[k] for k in ['purpose','status','kernel_ref']})
    tree=subprocess.check_output(['git','ls-tree','-r','--name-only',C2,'outputs/lanes/c2/jobs/'],text=True).splitlines()
    assert inventory_paths=={p for p in tree if p.endswith('/manifest.json')}
    assert receipt['method_fits']==receipt['confirm_runs']==receipt['scientific_gpu_hours']==0
    out=dict(status='VERIFIED_C2_N_DOCUMENTS_AND_RECORDED_TIMELINE',c2_commit=C2,prereg_commit=PREREG,
        cohort_commit=COHORT,prereg_unchanged=True,branch='N',recorded_times=times,
        chronology_scope='Committed receipts plus exact C1 inbox delivery; cannot rule out unlogged reads or hidden/unrecorded jobs',
        report_table_contrasts=table_checks,displayed_numbers_checked=54,c3_primary_proof=proof,
        cohort_checks=cohorts,source_ids_disjoint=True,retained_job_inventory=jobs,
        scientific_values_recomputed_locally=False,pins=pins,
        limitations=['No universal blinding claim; C2-DEV001 remains disclosed',
                     'Metadata disjointness is not waveform/artist/checkpoint-training independence',
                     'Synthetic power not independently recomputed in this audit',
                     'N closes the registered mechanism route; it does not prove no useful method can exist'])
    (ROOT/'outputs/lanes/c3/provenance/c2_negative_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    lines=['# C3 audit of C2 branch N','',
        'Pinned C2 delivery: '+C2+'. Blind prereg: '+PREREG+'.',
        'Disposition N matches the unchanged prereg mapping and the independently verified C1 primary verdict/subreason. All18 displayed contrasts (54 numbers) round correctly from C3-verified primary summaries.',
        'The reported chronology is consistent: prereg push '+times[0]+'; C1 delivery '+times[1]+'; recorded first opening '+times[2]+'. The exact delivered message is present in the shared inbox and its hash matches. These records cannot establish absence of unlogged prior reads.',
        'Dev144 and confirm240 metadata bytes are unchanged from the cohort authority. Source IDs are unique, mutually disjoint and disjoint from the recorded4374-source exclusions. This does not validate artist independence, waveform identity or unknown checkpoint exposure.',
        'The complete retained Git job inventory contains two CPU bootstraps and one synthetic-power job, all terminal with output hashes checked. It supports the scoped no-method/confirm statement in the report; it is not a forensic proof that no unrecorded remote job existed.',
        'Interpretation is appropriately limited: A−B intervals containing zero are not equivalence; NO_DOMINANT_STAGE does not show blanket separator failure, additive causal effects or absence of possible vocal-restoration gains. No V/T restart or confirm follows from this audit.',
        '',
        'Design review: conjunction of four endpoints within a comparator is an intersection-union claim. Bonferroni across four comparator claims is conservative for a claim requiring all comparators and supports separate family control when marginal intervals are valid. The registered percentile bootstrap offers approximate coverage only. Its synthetic power calculations do not establish power of the full conjunction; the prereg explicitly retains that limitation.',
        'No concrete mismatch found in this audited scope. Synthetic-power numerical verification and any future full-harness validation remain separate.',
        '',
        'Evidence: outputs/lanes/c3/provenance/c2_negative_audit.json. No C2 files or verdicts were changed.']
    (ROOT/'docs/lanes/c3/C2_NEGATIVE_AUDIT.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps(dict(status=out['status'],displayed_numbers_checked=54,cohort_sources=len(all_ids),retained_jobs=len(jobs))))


if __name__=='__main__':main()
