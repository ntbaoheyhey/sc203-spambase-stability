"""Interim A1-A20 evidence map, not Final Z or scientific authorization."""
from common import *
from collections import Counter
from decimal import Decimal


def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()


def main():
    ctx=launch('requirement-evidence-audit',__file__,device='document-audit',
        parameters=dict(final_z=False,new_metric_calls=0,new_gpu_hours=0,
                        official_waveform_reads=0,scientific_gates_changed=False))
    dest=OUT/'requirement-evidence-audit';dest.mkdir()
    prior=git('show','HEAD:'+str(REGISTRY)).encode()+b'\n'
    assert REGISTRY.read_bytes().startswith(prior), 'Registry prefix changed'
    root=OUT
    def pin(name):
        p=(DOCS/name[4:]) if name.startswith('doc:') else root/name
        return artifact(p)
    def receipt(name):
        return read(root/name)
    inputs=[
        'startup-inventory.json','prereg-commit.json','research-final/result.json',
        'run1400_download_parallel_receipt.json','baseline-analysis/result.json',
        'baseline-analysis/overlap.json','step0-summary/result.json',
        'pq-baseline-audit-v2/result.json','val64-verification/result.json',
        'val64-budget-final/result.json','d1-push-verified.json',
        'ta-addendum-d1-v2/review-v3.json','v15-completion-ingestion/result.json',
        'official-execution-preflight-v2/result.json','resume-checkpoint-1712.json',
        'bootstrap-fad/result.json']
    put(dest/'intent.json',dict(utc=now(),inputs=[pin(n) for n in inputs],
        parameters=ctx['parameters'],head=git('rev-parse','HEAD')))
    research=receipt('research-final/result.json')
    counted=[s for s in research['sources'] if s['new_vs_prior_reviews'] and s['read_status']=='READ_FULL']
    assert len(counted)==research['new_count']==15
    assert sum(2024<=s['first_preprint_year']<=2026 for s in counted)==11
    source_pin_count=0
    for s in research['sources']:
        for key in ('text','pdf'):
            assert artifact(s[key]['path'])==s[key]
            source_pin_count+=1
    assert set('abcdef')<=set(g for s in research['sources'] for g in s['groups'])
    baseline=receipt('baseline-analysis/result.json')
    for p in baseline['outputs']:assert artifact(p['path'])==p
    assert baseline['scalar_cells']==1284 and baseline['overlap_samples']==98
    assert receipt('run1400_download_parallel_receipt.json')['verified']==5600
    overlap=receipt('baseline-analysis/overlap.json')
    assert overlap['sample_count']==overlap['source_count']==98
    step=receipt('step0-summary/result.json');pq=receipt('pq-baseline-audit-v2/result.json')
    assert step['lag_flags']==387 and step['gate_allowed_files']==14
    assert step['parity']['failed_by_metric']=={'kl_x1000':139} and pq['failed_pq_checks']==4
    prereg=receipt('prereg-commit.json')
    assert sha(DOCS/'PREREG_v16_B1.md')==prereg['prereg_sha256']
    subprocess.run(['git','merge-base','--is-ancestor',prereg['sha'],'HEAD'],check=True)
    freeze_exists=Path('FROZEN_SELECTION_v16.json').exists()
    assert not freeze_exists, 'Reaudit if a real freeze has been authorized'
    d1=receipt('d1-push-verified.json');d1review=receipt('ta-addendum-d1-v2/review-v3.json')
    assert d1['before_deadline'] and d1review['status']=='PASS'
    assert artifact(d1['pdf']['path'])==d1['pdf']
    assert artifact(d1['visual_and_source_review']['path'])==d1['visual_and_source_review']
    for n in ('TA_ADDENDUM_DIRECTION_B.md','TA_ADDENDUM_DIRECTION_B.pdf'):
        assert (DOCS/n).read_bytes()==subprocess.check_output(['git','show',d1['local_head']+':docs/v16/'+n])
    assert len(d1review['visual_review']['pages'])==4
    val=receipt('val64-verification/result.json');budget=receipt('val64-budget-final/result.json')
    assert val['official_split']=='val' and val['verified_wavs']==256 and val['source_overlap_run1400']==0
    assert budget['conservative_t4_hours']<=budget['t4_hours_reserved']==1
    ledger_paths=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    ledger=sum(Decimal(str(json.loads(line)['t4_hours'])) for p in ledger_paths for line in p.read_text().splitlines() if line)
    hist=[]
    for line in git('log','--reverse','--format=%H %cI','--','docs/v16/HANDOFF_v16.md').splitlines():
        head,stamp=line.split();hist.append(dict(head=head,utc=dt.datetime.fromisoformat(stamp).astimezone(dt.timezone.utc).isoformat()))
    gaps=[dict(before=a['head'],after=b['head'],before_utc=a['utc'],after_utc=b['utc'],
        minutes=(dt.datetime.fromisoformat(b['utc'])-dt.datetime.fromisoformat(a['utc'])).total_seconds()/60)
        for a,b in zip(hist,hist[1:])]
    over60=[g for g in gaps if g['minutes']>60];over75=[g for g in gaps if g['minutes']>75]
    put(dest/'handoff-cadence.json',dict(utc=now(),history=hist,gaps=gaps,over60=over60,over75=over75,
        interpretation='Committed semantic handoffs only; intermediate17:12resume JSON is retained but does not document a committed semantic handoff. No idleness inferred.'))
    assert len(over60)==1 and not over75
    items=[]
    def add(i,status,summary,evidence,remaining=''):
        items.append(dict(id='A'+str(i),status=status,verified_scope=summary,
            evidence=[pin(n) for n in evidence],remaining=remaining))
    add(1,'PASS','Startup and completed v15 controllers inventoried; no duplicate/kill recorded.',
        ['startup-inventory.json','v15-completion-ingestion/result.json'])
    add(2,'PASS','15 new full-text readings,11 recent first preprints; all six topic groups. Source hashes rechecked, no new reading claimed.',
        ['research-final/result.json','doc:LIT_REVIEW_v16.md','doc:LIT_READING_NOTES.md'])
    add(3,'PASS','Comparison and explicit reasoned FAIL14/21 satisfy the acceptance alternative; the scientific rubric itself remains FAIL.',
        ['doc:NOVELTY_AND_DIRECTION_DECISION.md'],'No method-readiness or A/A* efficacy claim.')
    add(4,'PASS','Original preregistration hash and ancestor commit verified; no official B1 metric exists.',
        ['prereg-commit.json','doc:PREREG_v16_B1.md'])
    add(5,'FAIL','Step0 checks performed; format support and deterministic path documented. Raw lag gate and external KL/PQ parity fail.',
        ['step0-summary/result.json','pq-baseline-audit-v2/result.json','doc:B1_STEP0_CHECKS.md'],
        'Resolve scientific gates or receive an explicit scoped protocol amendment; diagnostics are not a PASS.')
    add(6,'FAIL','Fixed B1 implementation/fixture checks exist; official B1-0/C and comparator experiment NOT SCORED.',
        ['doc:B1_TEST_REPORT.md','doc:B1_STATISTICAL_IMPLEMENTATION.md'],
        'Real fixed experiment, all metrics/breakdowns, CI/Holm and empirical Pareto figure remain.')
    add(7,'FAIL','All23 baseline fidelity-budget groups and source CIs are present; B1-recovered component absent.',
        ['doc:FIDELITY_BUDGET.md'],'Complete B1 recovery only after permitted scoring.')
    add(8,'PASS','Both implementations match on identical WAVs; clip-labelled rows rescored on canonical/original/common support with history retained.',
        ['doc:CLIP_EVALUATOR_UNIFIED.md','clip-audit-dtypefix/result.json','baseline-reports/clipping_summary.json'])
    add(9,'PASS','Source-grouped FAD-vs-n and extrapolation complete with uncertainty/reference-coupling limitations; paper gap not explained.',
        ['doc:FAD_SAMPLE_SIZE.md','doc:FAD_REFERENCE_COUPLING.md','bootstrap-fad/result.json'])
    add(10,'PASS','Run1400 inventory and5600hash receipts,98exact overlaps and per-sample pipeline deviation exist.',
        ['run1400_download_parallel_receipt.json','baseline-analysis/result.json','baseline-analysis/overlap.json','doc:OVERLAP_1400_vs_474.md'])
    add(11,'PASS','64official-val sources/256WAV verified; full1T4h reservation retained; conservative0.742789h bound, not exact billing.',
        ['val64-verification/result.json','val64-budget-final/result.json','doc:VALIDATION_GENERATION.md'])
    add(12,'PASS_TO_DATE','No official selection trial/freeze/selected-test score; metadata confirms source-disjoint val/test.',
        ['official-execution-preflight-v2/result.json','doc:WS5_FROZEN_TEST_CONTRACT.md'],
        'Recheck after any later real selection; fixture freezes are not official freezes.')
    add(13,'NA','No real WS5 trials. fANOVA/PED-ANOVA fixture execution is implementation evidence only.',
        ['doc:WS5_BUDGETED_EXECUTION.md','doc:WS5_TRIAL_ACCOUNTING.md'],
        'Real-trial importance required if official WS5 runs.')
    add(14,'PASS','Documented why full oracle is not identified by supplied parameters: normalization/DC/IRs/noninvertibility. Partial operator controls are not a restoration pilot.',
        ['doc:C_ORACLE_PILOT.md','operator-source-audit/result.json'],
        'Partial validation oracle remains unscored under the current evaluator gate.')
    add(15,'FAIL','ListeningUI and26roundtrips prepared; no real B1 audio or final delivery QA.',
        ['doc:listening_kit/README.md'],'Render permitted B1, loudness-match and verify all listening conditions; human recruits.')
    add(16,'PASS','Separate MD/PDF delivered before deadline;4pages visually reviewed; unchanged delivered bytes verified.',
        ['d1-push-verified.json','ta-addendum-d1-v2/review-v3.json'])
    add(17,'FAIL','One68.7167minute gap between committed semantic handoffs exceeds60; none exceeds75 within v16.',
        ['resume-checkpoint-1712.json','doc:OPERATIONAL_DEVIATIONS.md'],
        'Keep cadence going; do not erase historical noncompliance or infer idle time.')
    add(18,'FAIL','Current restrictions retained; historical absolute-path publication violation prevents a full historical PASS.',
        ['doc:OPERATIONAL_DEVIATIONS.md'],'Reverify current privacy/draft status at publication and FinalZ; no claim of perfect historical compliance.')
    add(19,'PASS_TO_DATE','Current reports separate verified facts from hypotheses; P1-full329 explicitly official-test exploratory.',
        ['doc:V15_RECEIPT_INGESTION.md','doc:NOVELTY_AND_DIRECTION_DECISION.md','doc:PAPER_ROADMAP_v3.md'])
    add(20,'PENDING','Current time is before09Nov13:00Z; this is an interim map, not FinalZ.',
        ['doc:HANDOFF_v16.md'],'Continue authorized independent work; FinalZ requires line-by-line backlog and final acceptance/report at cutoff or realSTOP.')
    result=dict(utc=now(),status='INTERIM_EVIDENCE_AUDITED',final_z=False,items=items,
        counts=dict(Counter(i['status'] for i in items)),source_pins_verified=source_pin_count,
        original_scientific_gates_unchanged=True,official_b1_scores=0,real_selection_trials=0,
        frozen_selection_exists=freeze_exists,metric_calls=0,new_gpu_hours=0,
        encumbered_t4_hours=str(ledger),ledgers=[artifact(p) for p in ledger_paths],
        cadence=artifact(dest/'handoff-cadence.json'),D1_bytes_unchanged=True,
        limitation='Snapshot audit of recorded evidence; no inference rerun or claim that the final acceptance has passed.')
    put(dest/'result.json',result)
    lines=['# Interim requirement/evidence map - not Final Z','',
        'This is a snapshot of the v16 acceptance checklist. PASS is restricted to the scope shown; it does not make the project complete. A3 is satisfied by its explicit-failure alternative, while B1 still scores14/21. A12/A19 remain provisional until the last run. No scientific gate changed.','',
        '| ID | Status | Verified evidence and remaining work |','|---|---|---|']
    for item in items:
        paths='; '.join('`'+p['path']+'`' for p in item['evidence'])
        lines.append('| '+item['id']+' | '+item['status']+' | '+item['verified_scope']+' '+item['remaining']+' Evidence: '+paths+' |')
    lines+=['','## What remains executable without changing the scientific gates','',
        'Source/claim review, metadata/provenance checks, prospective official-controller binding with refusal tests, statistical/report review and handoff/FinalZ preparation. No new official B1 render, score, selection or trained pilot is licensed by a metadata audit. Do not repeat completed fixture model calls without a new causal reason.','',
        'The current main dependency is the original Step0/external-parity gate, not missing downloads or inference. The combined amendment remains pending. Original lag and KL/PQ failures stay recorded. Scientific success remains unmeasured.','',
        f'Encumbered ledger: {ledger}T4-h; no new allocation. Detailed immutable audit: `{dest}/result.json`.']
    target=DOCS/'REQUIREMENT_EVIDENCE_MAP.md';target.write_text('\n'.join(lines)+'\n')
    deviation=DOCS/'OPERATIONAL_DEVIATIONS.md'
    (dest/'OPERATIONAL_DEVIATIONS.previous.md').write_bytes(deviation.read_bytes())
    with deviation.open('a') as stream:
        stream.write('\n'+now()+': Interim cadence audit found68min43s between committed semantic handoffs11b652c(16:22Z) and5a611aa5(17:30:43Z), exceeding60min. A17 cannot be a fullPASS. The17:12resume JSON records active work but is not proof of a committed semantic handoff. No within-v16 committed gap exceeds75min, and no idle period is inferred. Evidence: requirement-evidence-audit/handoff-cadence.json.\n')
    # Evidence pins describe the audited pre-append document, which is retained.
    put(dest/'deviation-preservation.json',dict(original=artifact(dest/'OPERATIONAL_DEVIATIONS.previous.md'),
        current=artifact(deviation),reason='Append newly verified60minute cadence exception; no historical rewrite.'))
    record(ctx,'v16_requirement_evidence_audit',
        [p for p in dest.iterdir() if p.is_file()]+[target],status='PASS',
        acceptance_status='INCOMPLETE',all_acceptance_pass=False)
    print(json.dumps(dict(status=result['status'],counts=result['counts'],
        largest_committed_handoff_gap_minutes=max(g['minutes'] for g in gaps),metric_calls=0)))


if __name__=='__main__':main()
