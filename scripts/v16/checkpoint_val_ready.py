"""Commit verified validation extension and official adapters before real selection."""
from common import *
import py_compile


def main():
    ctx = launch('validation-ready-checkpoint', __file__, parameters=dict(new_gpu_hours=0, real_trials=0))
    dest = OUT/'validation-ready-checkpoint'
    dest.mkdir()
    verified = read(OUT/'val-extension-verification/result.json')
    assert verified['status'] == 'PASS' and verified['additional_files'] == 32
    fixed = len(list((OUT/'local-only/b1-official-fixed/campaign/samples').glob('*.json')))
    sources = sorted(Path('scripts/v16').glob('b1_val_*.py'))
    sources += [Path('scripts/v16')/(name+'.py') for name in
                ('verify_val_extension','audit_val_extension_adapter','checkpoint_val_ready')]
    for p in sources:
        py_compile.compile(str(p), doraise=True)
    handoff = DOCS/'HANDOFF_v16.md'
    (dest/'HANDOFF.previous.md').write_bytes(handoff.read_bytes())
    text = f'''# v16 handoff — verified validation72 ready for selection

Semantic checkpoint: {now()}. Continue until 2026-11-09 13:00Z or root STOP.
Use this shared-project worktree and branch research-v5-panel. Preserve the other
home clone. PR #4 remains private/open/draft. Do not ask again for the authorized
KL/PQ/lag amendments (356e9f90); retain the original external FAIL results.

## Current verified state

Fixed B1 controller PID 31306 is running, with {fixed}/1400 durable sample
receipts at this checkpoint. It uses the committed canonical runtime and all
comparators. Do not kill, duplicate, alter its bound files, or use partial test
results for selection. No full-cohort verdict yet.

All eight additional validation samples downloaded from revision-pinned parquet
and completed V/S inference on MPS in 107.63 seconds. All 32 WAVs passed SHA256,
PCM16, stereo, sample-rate and support checks; each clean hash equals its already
verified original source. The separate extension manifest has 72 samples from
the same 64 official-val sources, unchanged inner/outer folds and zero test
source overlap. Metadata support is complete in all 25 fitting partitions;
numeric normalizer adequacy remains to be checked. The original 64 T4 outputs
are unchanged; eight MPS additions imply mixed-device validation. No T4 added.

The official validation adapters are now being committed before a first real
controller launch. Their inherited synthetic arithmetic remains separately
archived. The extension adapter passed 10/10 controls, including rejection of
test rows, changed folds, changed clean audio, duplicates and reordered samples.
Real memory/file control and trial execution are still pending at this checkpoint.

Reading gate passed 15 new full sources (11 recent), but novelty rubric remains
14/21 FAIL; no learned training is authorized by that recommendation. D1 MD/PDF
remain the unchanged delivered versions at 7e97845e. Ledger remains
35.495520382 encumbered T4h; the WS4 one-hour reservation is fully charged.

## Next actions

1. Verify committed validation prepare(), then run one bounded trial through
   b1_val_controller.py in .qa/v16-metrics311. The child uses .qa/v14-device.
   Common-prefix memory/file control must pass before candidate scoring.
2. Inspect execution health and fitting-only numeric support; continue the SAME
   study to at most 150 total allocations (30 per seed/fold). Preserve every
   failure, source fold and guard threshold. No test selection.
3. Retain chosen artifacts and commit FROZEN_SELECTION before a single selected
   test pass. The official selected-test adapter remains to be connected.
4. After 1400 fixed scores, run b1_official_analysis.py with checkpoint recovery;
   add descriptive lag strata without changing the 4600-slot Holm family.
5. Update results, listening kit and paper from complete evidence. The user
   recruits listeners; never contact anyone. Handoff/commit/push at most 60 min,
   STOP checks before launches/every 15 min. Final Z at 13:00Z or real STOP.

Scientific efficacy, full runtime, final selection, human listening results and
exact external parity remain unresolved. Do not call B1 a win yet.
'''
    handoff.write_text(text)
    (dest/'HANDOFF_v16.md').write_text(text)
    note = DOCS/'WS5_OFFICIAL_EXECUTION.md'
    note.write_text(f'''# Official validation execution

Checkpoint {now()}: 32/32 additional WAVs verified; 72 samples from 64 official-val
sources, no test-source overlap, original source folds unchanged. The first 64
samples are T4 outputs; eight supplemental variants are MPS float32. Mixed-device
effects are disclosed, not assumed equivalent. The supplemental generation used
zero additional T4 hours. Selection remains limited to 150 allocated trials.

The adapter rejects test data and changed identities. Ten metadata controls
passed before official binding. The full synthetic integration is documented in
WS5_BUDGETED_EXECUTION.md; those fixture results are not scientific trials.
Actual common-prefix scorer identity, numeric normalizers and the real study
remain pending. No frozen selection or selected test result exists.

Evidence: val-extension-verification, val-extension-mps,
val-extension-parquet and val-extension-adapter-audit under the v16 output root.
The accepted KL/PQ/lag amendment applies; original external failures remain.
''')
    result = dict(utc=now(),status='READY_PENDING_REAL_CONTROL',fixed_samples=fixed,
        validation_samples=72,validation_sources=64,additional_wavs_verified=32,
        real_trials=0,new_gpu_hours=0,compiled_modules=len(sources))
    put(dest/'result.json',result)
    record(ctx,'v16_validation_ready_checkpoint',[dest/'result.json',dest/'HANDOFF_v16.md',note],status='CHECKPOINT')
    selected = sources + [handoff,note,REGISTRY]
    for root in [dest,*[OUT/name for name in ('val-extension-verification','val-extension-mps',
            'val-extension-parquet','val-extension-adapter-audit')]]:
        selected += [p for p in root.rglob('*') if p.is_file()]
    selected += list(OUT.glob('val-extension-*-launch.json'))
    selected.append(Path(ctx['receipt']))
    selected = sorted(set(selected))
    assert not subprocess.check_output(['git','diff','--cached','--name-only']).strip()
    for p in selected:
        raw=p.read_bytes()
        assert not p.is_symlink() and len(raw)<5*2**20
        assert ('/'+'Users'+'/').encode() not in raw
        assert not re.search(rb'\b(?:gh[pousr]_|hf_|KGAT_)[A-Za-z0-9_-]{15,}',raw)
    subprocess.run(['git','add','--',*[str(p) for p in selected]],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    subprocess.run(['git','commit','-m','research(v16): verify validation72 and bind official selection adapters'],check=True)
    print(json.dumps(result))


if __name__=='__main__':
    main()
