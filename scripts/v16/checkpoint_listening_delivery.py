"""Checkpoint technical listening delivery while the original campaigns run."""
from common import *
from collections import Counter
import shutil


def main():
    ctx = launch('listening-delivery-checkpoint', __file__, device='local-audit',
                 parameters=dict(human_sessions=0, new_metrics=0, new_gpu_hours=0))
    dest = OUT / 'listening-delivery-checkpoint'
    dest.mkdir()
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only'], text=True).strip()
    delivery = DOCS / 'listening_kit/delivery-qa.json'
    assert read(delivery)['status'] == 'PASS'
    put(dest / 'intent.json', dict(utc=now(), delivery=artifact(delivery)))
    samples = list((OUT / 'local-only/b1-official-fixed/campaign/samples').glob('*.json'))
    for p in samples:
        pin = read(p)['sample']
        assert artifact(pin['path']) == pin
    events = [json.loads(s) for s in (OUT / 'local-only/b1-official-validation/study/journal/events.jsonl').read_text().splitlines()]
    slots = {}
    for event in events:
        details = event['details']
        if 'slot_id' in details and 'status' in details:
            slots[details['slot_id']] = details['status']
    counts = dict(Counter(slots.values()))
    process = subprocess.check_output(['ps', '-p', '68544,68611,68966', '-o', 'pid=,etime=,pcpu=,comm='], text=True)
    (dest / 'processes.redacted.log').write_text(redact(process))
    (dest / 'HANDOFF.previous.md').write_bytes((DOCS / 'HANDOFF_v16.md').read_bytes())
    current = now()
    handoff = f'''# v16 handoff — real listening kit delivered; B1 campaigns active

Semantic checkpoint: {current}. Continue until 2026-11-09 13:00Z or root STOP.
Worktree/branch research-v5-panel; private PR4 OPEN/draft verified with CLI.
User explicitly approved KL/PQ/lag amendments; never re-ask or relabel original
parity/lag failures as PASS. GitHub connector Transport closed; use CLI fallback.

## Verified

Fixed controller PID68544: {len(samples)}/1400 durable sample receipts. Original
validation controller PID68611 and worker PID68966 remain active: {len(slots)}
slots allocated, states {counts}. Slot0 and slot4 remain FAIL inside the150-slot
cap. No replacement trial, sampler reset or replay of ambiguous metric calls.
These are progress counts, not efficacy evidence. No final selection,
importance, freeze or selected-test result exists.

Real B1-0 listening kit is technically delivered: 24 main +2 training official
train items, plus7 separate previously heard test items. 217 stereo PCM24 WAVs,
8 VI/EN configurations, independent hash/audio/LUFS QA PASS, 228 browser checks
PASS,8 synthetic sessions/1302 supplementary rows. Four desktop screenshots
visually checked. The initial Copy loudness error of2.494LU was corrected in a
new version; maximum within-item spread now3.98e-7LU. Raw metric/B1 audio and all
earlier failures/kit versions preserved. No human listening sessions.
See docs/v16/listening_kit/OPERATOR.md and delivery-qa.json. The launcher verifies
479 public files and starts a local preview by default; user enables collection.

Selected retention/freeze/test and selected-analysis adapters remain uncommitted
pending final review. Existing lineage/transfer tests PASS; selected statistics
25/25 and rules25/25 PASS. Synthetic selected report rendered; its plot visually
reviewed. No scientific method verdict follows from these controls. Lag-stratum
adapter still needs generated-table verification. Do not edit any source bound
to either live campaign.

Research15 new full sources/11 recent; rubric14/21 FAIL prevents a learned
training recommendation. D1 MD/PDF at7e97845e unchanged. Ledger35.495520382
encumbered T4h; no new GPU use. Storage recovered by exact APFS clean-file clones;
no logical research artifact removed. Full campaign allowance and15GiB headroom
remain mandatory; current free space {shutil.disk_usage('.').free / 2**30:.2f}GiB.

## Assumed / unresolved

No B1 win or completion-time promise. Full fixed analysis, validation selection,
importance, freeze and selected test remain incomplete. User recruits listeners;
pilot duration/usability not established by synthetic QA. Selected-test retention
still requires a fresh36GiB allowance plus15GiB headroom after original runs.

## Exact next steps

1. Preserve original controllers; monitor earned-*-dispatch-v2 logs and receipts.
   No kill/duplicate or bound-source edits. Check STOP before each launch and
   every15min. Diagnose durable intents before any restart.
2. Finish review/controls and commit selected/lag adapters. After150 slots resolve,
   inspect complete selection and importance. No feasible positive winner means
   negative report and no freeze. Otherwise retain validation, commit evidence,
   create and commit freeze, then one selected pass after complete fixed campaign.
3. After1400 fixed samples, run full official analysis with durable group recovery,
   original4600-slot Holm family and descriptive387-flag lag report. Show all
   comparators/types and preserve KL/PQ/lag discrepancies. No partial selection.
4. Update roadmap/evidence map to current authorized/execution/delivery states.
   Complete independent C-oracle/paper work while B1 core is busy as permitted.
5. Semantic handoff/commit/push within60min; PR body only. FinalZ at13:00Z:
   honest acceptance/report and line-by-line backlog. Do not stop early.

Resume with this handoff and promptv16. Active execution, not FinalZ.
'''
    (DOCS / 'HANDOFF_v16.md').write_text(handoff)
    (dest / 'HANDOFF.md').write_text(handoff)
    result = dict(utc=current, status='PASS', fixed_samples=len(samples),
        validation_allocated=len(slots), validation_states=counts, listening=artifact(delivery),
        human_sessions=0, new_metrics=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_listening_delivery_checkpoint', [dest / 'intent.json', dest / 'result.json',
        dest / 'HANDOFF.md'], status='PASS')
    directories = ['listening-kit', 'listening-loudness-repair', 'listening-server-queue-repair',
        'listening-real-audio-qa', 'listening-real-audio-qa-v2', 'listening-real-browser-qa',
        'listening-real-browser-qa-v2', 'listening-real-browser-qa-v3', 'listening-real-browser-qa-v4',
        'listening-delivery', 'listening-delivery-checkpoint']
    selected = [str(DOCS / 'HANDOFF_v16.md'), str(REGISTRY)]
    selected += [str(p) for p in (DOCS / 'listening_kit').glob('*') if p.is_file()]
    selected += ['scripts/v16/' + n + '.py' for n in ('finalize_listening_delivery', 'start_listening',
        'checkpoint_listening_delivery', 'qa_listening_audio', 'repair_listening_loudness',
        'run_listening_real_browser_qa', 'listening_server')]
    selected.append('scripts/v16/qa_listening_browser.js')
    for name in directories:
        selected += [str(p) for p in (OUT / name).rglob('*') if p.is_file()]
        launch_file = OUT / (name + '-launch.json')
        if launch_file.exists(): selected.append(str(launch_file))
    prior = subprocess.check_output(['git', 'show', 'HEAD:' + str(REGISTRY)])
    assert REGISTRY.read_bytes().startswith(prior)
    for name in sorted(set(selected)):
        p = Path(name)
        assert p.is_file() and not p.is_symlink() and p.stat().st_size < 8_000_000
        raw = p.read_bytes()
        assert ('/' + 'Users' + '/').encode() not in raw, 'Absolute local path: ' + name
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}', raw), 'Credential-like text: ' + name
    subprocess.run(['git', 'add', '--', *sorted(set(selected))], check=True)
    subprocess.run(['git', 'diff', '--cached', '--check'], check=True)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
