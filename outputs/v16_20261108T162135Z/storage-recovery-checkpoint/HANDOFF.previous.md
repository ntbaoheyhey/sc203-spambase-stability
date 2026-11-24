# v16 handoff — verified validation72 ready for selection

Semantic checkpoint: 2026-11-09T00:11:35.925700+00:00. Continue until 2026-11-09 13:00Z or root STOP.
Use this shared-project worktree and branch research-v5-panel. Preserve the other
home clone. PR #4 remains private/open/draft. Do not ask again for the authorized
KL/PQ/lag amendments (356e9f90); retain the original external FAIL results.

## Current verified state

Fixed B1 controller PID 31306 is running, with 53/1400 durable sample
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
