"""Commit one metadata-only progress handoff; never launch or alter scorers."""
from common import *
import argparse
from collections import Counter
from decimal import Decimal


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label',required=True)
    parser.add_argument('--extra',nargs='*',default=[])
    args=parser.parse_args()
    if not re.fullmatch(r'[a-z0-9-]+',args.label):raise ValueError('Portable label required')
    stop()
    assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='research-v5-panel'
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],text=True).strip()
    name='progress-checkpoint-'+args.label
    ctx=launch(name,__file__,device='metadata-git',parameters=dict(new_metric_calls=0,new_gpu_hours=0,processes_changed=False))
    dest=OUT/name;dest.mkdir()
    events=[json.loads(x) for x in (OUT/'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots={e['details']['slot_id']:e['details'] for e in events if 'slot_id' in e['details']}
    states=dict(Counter(x['status'] for x in slots.values()))
    fixed=list((OUT/'local-only/b1-official-fixed/campaign/samples').glob('*.json'))
    ledgers=[V8/'budget-ledger-accounts.jsonl',Path('registry/v15-gpu-ledger.jsonl'),Path('registry/v16-gpu-ledger.jsonl')]
    hours=sum(Decimal(str(json.loads(line)['t4_hours'])) for p in ledgers for line in p.read_text().splitlines() if line.strip())
    raw=subprocess.check_output(['ps','-Ao','pid,ppid,etime,%cpu,%mem,command'],text=True)
    processes=[redact(line) for line in raw.splitlines() if any(s in line for s in
        ('scripts/v16/resume_campaign_rolling.py','scripts/v16/run_b1_earned_budget.py fixed','scripts/v16/resume_validation_after_rename.py',
         'scripts/v16/b1_val_worker.py','scripts/v16/b1_official_analysis.py','scripts/v16/b1_selected_execution.py'))]
    stamp=now()
    snapshot=dict(utc=stamp,fixed_completed=len(fixed),validation_allocated=len(slots),
        validation_states=states,validation_per_fold=[sum(x['fold']==f for x in slots.values()) for f in range(5)],
        processes=processes,encumbered_t4_hours=str(hours),ledgers=[artifact(p) for p in ledgers],
        selection_exists=(OUT/'b1-official-validation/selection.json').exists(),
        freeze_exists=Path('FROZEN_SELECTION_v16.json').exists(),
        new_metric_calls=0,new_gpu_hours=0,scientific_verdict=None)
    put(dest/'intent.json',snapshot)
    handoff=DOCS/'HANDOFF_v16.md';text=handoff.read_text()
    text=re.sub(r'Semantic checkpoint [^\n]+?\. Continue','Semantic checkpoint '+stamp+'. Continue',text,count=1)
    text=re.sub(r'with \d+/1400 durable sample receipts',f'with {len(fixed)}/1400 durable sample receipts',text,count=1)
    text=re.sub(r'Original validation now has \d+ allocated slots: [^\n]+\.',
        f'Original validation now has {len(slots)} allocated slots: {states}.',text,count=1)
    addition=('Runtime identity clarified from both bound receipts: actual fixed and\n'
        'validation audio scoring use NumPy1.26.4/SciPy1.14.1/Torch2.8.0, matching\n'
        'the reporting environment. NumPy2.1.3 belongs to the separate controller\n'
        'test environment. See reporting-runtime-identity/result.json; no live\n'
        'runtime or metric result changed.\n\n')
    if 'Runtime identity clarified from both bound receipts' not in text:
        text=text.replace('## Assumed / pending',addition+'## Assumed / pending')
    handoff.write_text(text)
    report=DOCS/'B1_TEST_REPORT.md';text=report.read_text()
    text=re.sub(r'Current status [^\n]+?fixed sample receipts are durable\.',
        f'Current status {stamp}: {len(fixed)}/1,400 fixed sample receipts are durable.',text,count=1)
    report.write_text(text)
    roadmap=DOCS/'PAPER_ROADMAP_v3.md';text=roadmap.read_text()
    text=re.sub(r'Updated [^.]+\.\d+\+00:00\.',f'Updated {stamp}.',text,count=1)
    text=re.sub(r'The fixed B1 campaign has \d+/1,400 durable samples\. The original validation study has \d+ allocated slots \([^\n]+?\);',
        f'The fixed B1 campaign has {len(fixed)}/1,400 durable samples. The original validation study has {len(slots)} allocated slots ({states});',text,count=1)
    roadmap.write_text(text)
    status=DOCS/'WS5_IMPLEMENTATION_STATUS.md';text=status.read_text()
    text=re.sub(r'Current [^\n]+?Slot10 reused',
        f'Current {stamp}: original selection continues; {len(slots)} slots allocated, states {states}. Slot10 reused',text,count=1)
    status.write_text(text)
    evidence=DOCS/'REQUIREMENT_EVIDENCE_MAP.md';text=evidence.read_text()
    text=re.sub(r'\d+/1400',f'{len(fixed)}/1400',text)
    evidence.write_text(text)
    quick=DOCS/'TA_QUICK_STATUS_20261109.md';text=quick.read_text()
    # Match the stable paragraph label, not its original one-use qualifier.
    # Otherwise every checkpoint after the first leaves the TA count stale.
    text, replacements=re.subn(r'(?m)^(\*\*B1 đang chạy:\*\* ).*?( Cả B1)',
        lambda match: match.group(1)+
            f'{len(fixed)}/1.400 mẫu đã lưu kết quả tại checkpoint {stamp}.'+
            match.group(2),text,count=1)
    if replacements!=1:
        raise RuntimeError('TA progress paragraph missing; refuse a stale checkpoint')
    text=text.replace('Trial đầu bị ngắt bởi kiểm dung lượng và được giữ là FAIL trong tổng hạn mức 150;',
        'Hai trial bị ngắt được giữ là FAIL trong tổng hạn mức 150;')
    quick.write_text(text)
    body=(OUT/'oracle-diagnostic-checkpoint/pr-body.md').read_text()
    body=re.sub(r'Current checkpoint \([^\n]+?Both scoring controllers',
        f'Current checkpoint ({stamp}): {len(fixed)}/1400 fixed B1 sample receipts are durable. '
        f'The original validation study has {len(slots)} allocated slots: {states}. Both scoring controllers',body,count=1)
    body+='\nThe 05:10Z full-campaign storage reservation stopped both scorers after 559 fixed completions and 51 validation allocations (48 complete, two historical failures, one pending). The reviewed continuation keeps 15 GiB headroom, an 8 GiB fixed-write window, the entire remaining validation allowance and both original category ceilings. Eight boundary controls passed. Both original campaigns resumed under commit 4701f672; no score, sampler, audio or scientific criterion changed. See docs/v16/BOUNDED_STORAGE_CONTINUATION.md.\n'
    body+='\nRuntime identity audit: both active audio scorers use NumPy 1.26.4 / SciPy 1.14.1 / PyTorch 2.8.0, the same packages used by the report environment. NumPy 2.1.3 belongs to the controller test environment. No scorer or result changed.\n'
    body+='\nRead-only quota at 2026-11-09 05:39Z: aajayagh 23.688817 hours and lquangnhtt 29.621491 hours available, neither reserved. No notebook was submitted. Weekly quota is distinct from the unchanged conservative project ledger and per-workstream authorization. See docs/v16/QUOTA_STATUS_20261109.md.\n'
    body+='\nA metadata-only disk-growth observation at 05:48Z projects a possible rolling-reservation refusal near the last 51 fixed samples if recent average allocation persists. This is a planning estimate, excluding later external and validation writes, not a runtime guarantee or a changed execution gate. Preserve all outputs and diagnose actual remaining writes if a refusal occurs. See docs/v16/REPORTING_CAPACITY.md.\n'
    body+='\nFinal validation comparison has a prepared, reviewed availability adapter for the two original lost metric calls. It retains both failed slots and every candidate, marks only exactly diagnosed requests unavailable, and cannot allocate trials. Fourteen generated controls passed, including final comparison with the original 150-slot accounting. The adapter is not installed in either active process; continuation requires all original trials and five outer evaluations to finish and the existing controller to stop with the exact diagnosed refusal. Unknown failures remain fatal. See docs/v16/WS5_FINAL_AVAILABILITY.md.\n'
    body+='\nThe future selected-test pass requires 51 GiB free at its initial preflight, separately from fixed completion and a committed validation choice. Free space increased to 151.47 GiB at 07:16Z; the cause is undetermined and this continuation deleted no research output. The updated fixed-end mean-growth projection is 86.75 GiB, superseding the earlier shortage forecast for current planning, but excluding future validation, retention, analysis and external writes. Check real capacity before any selected launch. See docs/v16/REPORTING_CAPACITY.md.\n'
    body+='\nThe future freeze now binds any successful final-availability continuation to its exact selection, importance, journal, original failures and lost-call evidence. Sixteen generated lineage controls pass; the real incomplete selection still refuses before creating a freeze. All 36 source/control pins of the two active campaigns and the delivered D1/paper hashes remain unchanged. No selection, additional trial, official metric or new GPU hour resulted. See docs/v16/WS5_SELECTION_RECOVERY_PROVENANCE.md.\n'
    body+='\nThe Fidelity Budget introduction now correctly identifies complete analysis as pending under the approved amendment. The retained delivery audit has two historical research-document hash differences, resolved by the recorded bibliography correction and additive precedent supplement. All 34 source/prior-review/notes pins match; the original FAIL and the unrecovered pre-correction review-byte limitation remain explicit. No active bound document or scorer changed. See docs/v16/RESEARCH_RECEIPT_LINEAGE.md.\n'
    (dest/'pr-body.md').write_text(body)
    record(ctx,'v16_'+name.replace('-','_'),[dest/'intent.json'],status='METADATA_VERIFIED')
    old_registry=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old_registry)
    selected=[Path(__file__),REGISTRY,Path(ctx['receipt']),dest/'intent.json',dest/'pr-body.md',
        handoff,report,roadmap,status,evidence,quick]
    for name in args.extra:
        p=Path(name)
        if p.is_absolute() or '..' in p.parts or not p.is_file():raise ValueError('Explicit workspace-relative file required')
        if not str(p).startswith(('docs/v16/','scripts/v16/','outputs/v16_20261108T162135Z/')):raise ValueError('Unexpected scope')
        if '/local-only/' in str(p):raise ValueError('Local-only file cannot be published')
        selected.append(p)
    selected=sorted(set(portable_path(p) for p in selected))
    for name in selected:
        p=Path(name);data=p.read_bytes()
        assert not p.is_symlink() and len(data)<8_000_000 and p.suffix not in ('.wav','.npy','.pickle'),name
        assert ('/'+'Users'+'/').encode() not in data,name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',data),name
    subprocess.run(['git','add','--',*selected],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    stop()
    for name,cmd in [('commit',['git','commit','-m','docs(v16): checkpoint active campaigns and verified runtime identity']),
                     ('push',['git','push','origin','HEAD:refs/heads/research-v5-panel'])]:
        result=subprocess.run(cmd,capture_output=True,text=True)
        (dest/(name+'.redacted.log')).write_text(redact(result.stdout+'\n'+result.stderr))
        if result.returncode:raise RuntimeError(name+' failed; inspect preserved log')
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    assert subprocess.check_output(['git','ls-remote','origin','refs/heads/research-v5-panel'],text=True).split()[0]==head
    result=dict(utc=now(),status='PASS',head=head,snapshot=artifact(dest/'intent.json'),
        new_gpu_hours=0,pr_body_update_pending=True)
    put(dest/'result.json',result)
    print(json.dumps(result))


if __name__=='__main__':main()
