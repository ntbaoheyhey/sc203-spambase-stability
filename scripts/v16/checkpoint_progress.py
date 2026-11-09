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
         'scripts/v16/resume_validation_final_availability.py',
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
    completed_validation_note=''
    completed_validation=OUT/'completed-validation-analysis/result.json'
    if completed_validation.exists():
        analysis=read(completed_validation)
        review=OUT/'completed-validation-report/review.json'
        if (analysis['status']!='PASS' or not review.exists() or read(review)['status']!='PASS'
            or any(artifact(p['path'])!=p for p in analysis['outputs'])):
            raise RuntimeError('Completed-validation note requires reviewed unchanged evidence')
        completed_validation_note=('The 150 original validation slots have resolved (148 complete, two failures), '
            'and all five outer evaluations are complete. A separate verified copy of that complete journal '
            'produced fANOVA/PED-ANOVA in all five studies without touching the live controller or invoking metrics. '
            'The outer selection procedure gives pooled delta mel-SSIM +0.207969 and delta PQ +0.016005, '
            'but fails the compression target guard (0.084533 > 0.05); three of five folds are feasible. '
            'This is procedure evaluation on validation, not a fixed-method test win. '
            'See `docs/v16/WS5_COMPLETED_TRIAL_ANALYSIS.md`. Its supplemental importance does not replace '
            'the original controller output required for freezing.\n\n')
    body=f"""This draft reproduces the SonicMaster checkpoint on its original dataset and tests whether transferring its spectral edits to the input can recover detail lost by the VAE. Run1400 (200 official-test sources, seven variants each) is the main reproduction; Mac R2-alt474 is the pipeline/device control. P1-full329 remains exploratory. This is neither training from scratch nor a reproduction of every paper experiment.

Run1400 All: KL ×1000 0.8868 (source-bootstrap 95% CI [0.8247, 0.9504]), mel-SSIM 0.6114 [0.6028, 0.6202], and Audiobox PQ 7.6938 [7.6210, 7.7620]. Paper values are 0.888, 0.609 and 7.705. FAD 0.109114 remains above the paper's 0.073; the finite-pool sample-size analysis does not explain that gap. The VAE roundtrip's fidelity loss motivates B1 but does not establish a B1 win.

Current checkpoint ({stamp}): {len(fixed)}/1400 fixed B1 sample receipts; {len(slots)}/150 validation allocations, states {states}. The original campaigns retain their failed slots, sampler and 30-slot-per-fold limits. Full fixed-cohort statistics, final validation selection and its freeze-bound importance output, a committed freeze, selected test and scientific verdict remain pending. No new GPU allocation occurred.

{completed_validation_note}B1-0/B1-C and all preregistered controls use one canonical scoring environment under the explicit KL/PQ/lag amendment. All audio, 139 external KL differences, four PQ differences, 387 lag flags and seven win criteria are retained. Selection uses 72 examples from 64 source-disjoint official-validation sources, limited to EQ/Dynamics; 64 examples use T4 and eight use MPS. A selected configuration must be committed before its one test pass. The two historically lost metric requests cannot be replayed; final comparison has a reviewed, conditional availability continuation that preserves their failures and discloses unavailable candidates.

Delivered evidence includes all 5,600 WAV hashes, 98 exact overlap comparisons, canonical clipping rescoring, source-bootstrap baseline tables and FAD sensitivity. The exploratory true-parameter EQ oracle on 21 validation sources improves mel-SSIM over S by 0.358147 [0.336202, 0.380134] and PQ by 0.078632 [0.022898, 0.135314], but retains level errors; it is not a deployable method. The B1 listening kit passed technical QA (217 WAVs and 228 browser checks); no human listening sessions exist. Literature covers 15 new full texts, 11 recent; the direction rubric remains 14/21 FAIL and learned training is not recommended.

Implementation verification covers source isolation, trial accounting, receipt reuse, frozen-test enforcement and reporting. Parallel-statistics controls match their sequential references within each runtime; they are not efficacy evidence. The four-page D1 delivery and reviewed paper sections remain unchanged. Conservative encumbered project budget: {hours} T4h. Historical cadence/path deviations and research-document lineage are disclosed.

Review starting points: `docs/v16/TA_QUICK_STATUS_20261109.md`, `B1_TEST_REPORT.md`, `WS5_FINAL_AVAILABILITY.md`, `RESEARCH_RECEIPT_LINEAGE.md`, `OPERATIONAL_DEVIATIONS.md`, and `HANDOFF_v16.md`. The handoff contains exact evidence paths and continuation steps. Work continues until 2026-11-09 13:00Z or root STOP. Keep PR #4 private and draft; no merge or public release.
"""
    (dest/'pr-body.md').write_text(body)
    record(ctx,'v16_'+name.replace('-','_'),[dest/'intent.json'],status='METADATA_VERIFIED')
    old_registry=subprocess.check_output(['git','show','HEAD:'+str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(old_registry)
    selected=[Path(__file__),REGISTRY,Path(ctx['receipt']),dest/'intent.json',dest/'pr-body.md',
        handoff,report,roadmap,status,evidence,quick]
    for name in args.extra:
        p=Path(name)
        if p.is_absolute() or '..' in p.parts or not p.is_file():raise ValueError('Explicit workspace-relative file required')
        if not str(p).startswith(('docs/v16/','paper/v16/','scripts/v16/','outputs/v16_20261108T162135Z/')):raise ValueError('Unexpected scope')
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
