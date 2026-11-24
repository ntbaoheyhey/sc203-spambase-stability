# Scalar TRAIN parity audit — partial E1 deliverable

Two fixed historical TRAIN sources, 1430325 and 1622914, outside C2's new cohorts. Each compares C/X/S_off/S_on/P5 on raw/aligned whole/head/tail support: 60 rows total. All PQ, ViSQOL, Mel-SSIM and directional KL maximum absolute errors are exactly0 in the Kaggle parity receipts. Source/arm identity, support1320960, lag and evaluator binding match exactly. No new restoration inference was made.

Original criteria remain PQ/ViSQOL absolute1e-5, Mel1e-6, KL1e-7 plus relative1e-6. The separately requested C2 KL absolute1e-8 check also passes on these fixed fixtures. Observed PQ/ViSQOL error0 is below0.05/1000; this is a numerical parity finding on these inputs, not a perceptual noise-floor or universal-equality claim.

The machine-readable audit and per-job proofs are in outputs/lanes/c4/provenance/scalar_parity_audit.json. Exact private versions and original C1 reference result hashes are recorded there. Each proof checks remote source bytes against the submitted commit, privacy, version and every collected output hash. The original source binding is src/lanes/c4/eval/c1_sources.json (19 C1 files), with metric model/version/checkpoint pins in c1_metric_pins.json. Fixture inputs are parity_source_0.json and parity_source_1.json in provenance. No test60 result file or C2 method quality output was read.

For C3: after C1 merges a pinned C4 revision, use the immutable scalar source bundle and exact fixture/package specifications at that merge. Inspect original C1 TRAIN reference rows and produce an independent Kaggle receipt; do not treat C4's own rerun as the independent audit. All waveform/model/numerical work stays on Kaggle.

This supports a **partial infrastructure merge only**. FAD distribution parity, vocal scoring/extractor parity, independent C3 audit and full harness admission remain open. MMSNR's five controls and the eight admission-guard controls have separate verified receipts; they do not validate every extension. CLAP, current-source Zimtohrli and baseline/extractor smoke states must be read from their own manifests and proofs.

C1-012/C2-020 bind the preregistered N disposition. No C2-dependent dev/confirm, method search or full baseline FREEZE is authorized. No positive scientific-comparison claim follows from this audit.
