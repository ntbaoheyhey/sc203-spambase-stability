"""Refresh status documents before Final Z hashes them; never change a run."""
from common import *
import argparse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--observation', required=True)
    args = parser.parse_args()
    stamp = dt.datetime.now(dt.timezone.utc)
    if stamp < dt.datetime(2026, 11, 9, 13, tzinfo=dt.timezone.utc):
        raise RuntimeError('Cutoff status cannot be written before 13:00Z')
    obs = read(args.observation)
    if not 0 <= (stamp-dt.datetime.fromisoformat(obs['utc'])).total_seconds() <= 180:
        raise RuntimeError('Fresh operational observation required')
    if (obs['fixed_completed'] >= 1400 or obs['selection_exists'] or obs['freeze_exists']
            or obs['validation_states'] != {'FAIL': 2, 'COMPLETE': 148}
            or obs['validation_allocated'] != 150
            or obs['validation_activity']['outer_result_folds'] != list(range(5))):
        raise RuntimeError('Changed scientific state requires a separate review')
    if (DOCS/'ACCEPTANCE_v16.json').exists() or (DOCS/'REPORT_v16.md').exists():
        raise RuntimeError('Do not change documents already pinned by Final Z')
    ctx = launch('final-z-status', __file__, device='document-only',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0, processes_changed=False))
    dest = OUT/'final-z-status'; dest.mkdir()
    names = ['HANDOFF_v16.md', 'B1_TEST_REPORT.md', 'PAPER_ROADMAP_v3.md',
             'TA_QUICK_STATUS_20261109.md', 'WS5_IMPLEMENTATION_STATUS.md']
    put(dest/'intent.json', dict(utc=now(), observation=artifact(args.observation),
        previous_documents=[artifact(DOCS/name) for name in names],
        previous_commit=ctx['commit_sha'], parameters=ctx['parameters']))
    historical = DOCS/'handoff/PRE_FINAL_Z_20261109.md'
    with historical.open('x') as stream:
        stream.write((DOCS/'HANDOFF_v16.md').read_text())
    fixed = obs['fixed_completed']
    finals = obs['validation_activity']['final_candidate_result_files']
    utc = obs['utc']
    (DOCS/'HANDOFF_v16.md').write_text(f'''# v16 handoff — cutoff reached, B1 experiments unfinished

Semantic checkpoint {stamp.isoformat()}. The requested work window ended at
2026-11-09 13:00Z (20:00 Vietnam). `REPORT_v16.md` and `ACCEPTANCE_v16.json`
record Final Z; they do not claim the research objective complete. Branch is
`research-v5-panel`, private PR #4 remains draft. The complete earlier handoff
is preserved in `handoff/PRE_FINAL_Z_20261109.md`.

## Verified at cutoff

Snapshot `{args.observation}` at {utc}: fixed B1 {fixed}/1400 durable sample
receipts; all 150 original validation allocations resolved (148 COMPLETE,
two retained FAIL), five outer evaluations complete, final candidate comparison
{finals}/150 result indexes. These indexes are operational progress only.
No final selection, FROZEN_SELECTION or selected test exists. The original
fixed and validation controllers and model worker are preserved; current PID,
STOP and disk evidence are in the snapshot. Free disk was
{obs['disk_free_bytes']/2**30:.2f} GiB, not a reservation for future runs.

Run1400 is the main checkpoint reproduction, with all 5,600 WAV hashes verified.
R2-alt474 is the pipeline/device control; P1-full329 is official-test exploratory.
Overlap, unified clipping, baseline CIs and FAD sensitivity are delivered.
No full 7,000-example or training-from-scratch reproduction is claimed.

The completed outer validation procedure gives delta mel-SSIM +0.207969 and
delta PQ +0.016005, but compression worsening 0.084533 exceeds 0.05. Only
three of five folds are feasible. Five fold-specific choices are not a single
fixed-method test result. All fANOVA/PED-ANOVA studies and source reviews are
delivered separately; their importance cannot replace the official final
controller's freeze-bound output. See WS5_COMPLETED_TRIAL_ANALYSIS.md and
WS5_OUTER_BREAKDOWNS.md. The four current paper sections and original validation
PNG/SVG have matching review hashes and are in Git.

All original 139 KL mismatches, four PQ mismatches, 387 lag flags, audio and
seven success criteria remain. The explicit KL/PQ/lag amendment is approved;
do not ask again. Selection is official-val only. The 72-example cache covers
64 sources and 12 EQ/Dynamics labels, with 64 T4 and eight MPS examples; prior
validation exposure, mixed devices and seven absent labels remain limitations.

The conservative encumbered ledger is 35.495520382 T4h. This continuation adds
zero GPU hours. Read the v8, v15 and v16 ledgers and authorized account quota
before any new launch. Only aajayagh/lquangnhtt are authorized. Historical
cadence, absolute-path and publication failures remain in OPERATIONAL_DEVIATIONS.

## Pending and exact continuation

1. Make a fresh metadata observation; inspect original receipts and STOP.
   The cutoff watcher ends at 13:00Z, so do not assume a monitor remains active.
   Original controller PIDs were 92227/92388 and model worker 92592. Do not
   duplicate, kill or restart them while active. Inspect rolling-dispatch
   receipts/logs under the output root. A new failure needs diagnosis.
2. After all 1,400 fixed receipts **and** the original controller completion,
   run `PYTHONPATH=scripts/v16:src .qa/v14-device/bin/python scripts/v16/b1_official_analysis.py`.
   Review complete tables, all 23 groups, 1,000 source resamples, all 4,600 Holm
   slots, Pareto figure and the 387-flag descriptive lag strata. Only then
   update the B1 verdict, fidelity-budget recovery column and paper reviews.
3. The final validation comparison will encounter two known lost calls from
   failed slots 0/4. Wait for the exact recorded refusal, then follow
   WS5_FINAL_AVAILABILITY.md using the committed
   `resume_validation_final_availability.py` in `.qa/v16-metrics311` with
   `PYTHONPATH=scripts/v16:src`. It requires the original controller to have
   stopped, preserves all 150 allocations, reuses results, records the two
   unavailable candidates and cannot allocate trials. Do not replay ambiguous
   calls or use this recovery for another failure.
4. If final selection says NO_NONTRIVIAL_SELECTION, report it without a freeze.
   Otherwise compare official importance with the complete-trial snapshot,
   retain selected validation artifacts and commit selection/recovery provenance.
   Then create and commit FROZEN_SELECTION_v16.json before one selected-test pass,
   after fixed completion and the fresh 36 GiB plus 15 GiB storage gate.
   Follow WS5_SELECTION_RECOVERY_PROVENANCE.md and WS5_SELECTED_TEST_EXECUTION.md.
   The selected 2,300 Holm slots are a separate family. No test-informed choice.
5. Preserve cutoff acceptance evidence. Later progress requires a new labelled
   receipt/report version, not a silent rewrite of cutoff results.

The 21-source partial EQ oracle and its level limitations, B2 design, literature
and listening kit are delivered; no redundant pilot is needed. The direction
rubric is still 14/21 FAIL, so spare GPU quota alone does not permit learned
training. Listening kit QA covers 217 WAVs and 228 UI checks; no human sessions
exist. The user recruits listeners; never contact anyone. D1/v14/v15 delivery
bytes remain unchanged. See REPORT_v16.md for every backlog item and weaknesses.
''')
    p = DOCS/'B1_TEST_REPORT.md'; text = p.read_text()
    text = re.sub(r'Current status [^\n]+?fixed sample receipts are durable\.',
        f'Current status {utc}: {fixed}/1,400 fixed sample receipts are durable.', text, count=1)
    text = text.replace('This is progress, not a method verdict or Final Z.',
        'This is the cutoff progress snapshot, not a method verdict; see REPORT_v16.md for Final Z.')
    p.write_text(text)
    p = DOCS/'PAPER_ROADMAP_v3.md'; text = p.read_text()
    text = re.sub(r'Updated [^\n]+?\. This is', f'Updated {utc}. This is', text, count=1)
    text = text.replace('Work continues until 2026-11-09 13:00Z unless a real root STOP is present.',
        'The requested work window ended at 13:00Z; REPORT_v16.md records the cutoff with experiments unfinished.')
    text = re.sub(r'The fixed B1 campaign has \d+/1,400 durable samples\.',
        f'The fixed B1 campaign has {fixed}/1,400 durable samples.', text, count=1)
    p.write_text(text)
    p = DOCS/'TA_QUICK_STATUS_20261109.md'; text = p.read_text()
    text = text.replace('— sáng 09/11/2026', '— chốt 20:00 ngày 09/11/2026')
    text = text.replace('Cập nhật sau 07:00 VN;', 'Cập nhật tại mốc 20:00 VN;')
    text = text.replace('Chưa phải Final Z.',
        'Đây là mốc chốt Final Z; thí nghiệm còn chạy, xem REPORT_v16.md.')
    text = re.sub(r'(?m)^(\*\*B1 đang chạy:\*\* ).*?( Cả B1)',
        lambda m: m.group(1)+f'{fixed}/1.400 mẫu tại {utc}.'+m.group(2), text, count=1)
    text = text.replace('Bộ chạy đang so sánh cuối 150 cấu hình đã lấy mẫu;',
        f'Bộ chạy đang so sánh cuối 150 cấu hình đã lấy mẫu, đã có {finals}/150 biên nhận;')
    p.write_text(text)
    p = DOCS/'WS5_IMPLEMENTATION_STATUS.md'; text = p.read_text()
    start = text.index('Current '); end = text.index('\n\n', start)
    text = text[:start]+f'Current {utc}: all 150 original slots resolved (148 COMPLETE, two retained FAIL), all five outer evaluations complete, and {finals}/150 final candidate indexes present. The original final comparison continues; no selected configuration or freeze exists. Supplemental importance and the outer procedure are delivered, including the compression-guard failure. Earlier paragraphs below are historical implementation checkpoints.'+text[end:]
    p.write_text(text)
    put(dest/'result.json', dict(utc=now(), status='PASS',
        outputs=[artifact(DOCS/name) for name in names]+[artifact(historical)],
        new_metric_calls=0, new_gpu_hours=0, processes_changed=False,
        final_acceptance_must_be_generated_next=True))
    record(ctx, 'v16_final_z_status', [dest/'intent.json', dest/'result.json'], status='PASS')
    print(json.dumps(read(dest/'result.json')))


if __name__ == '__main__':
    main()
