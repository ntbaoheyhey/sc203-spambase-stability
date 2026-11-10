# Train-dev baseline preparation

Prepared under section 5e; no FGD training gate is opened. Use the frozen 64-source fgd-dev v2 official-train cohort for M1/B1-0, never choose or tune a method from this dev outcome. The original one-source pilot is COMPLETE and retained. Four disjoint stored-shard partitions prepare the remaining 63 sources, with whole-file LFS identity and per-clip first-seen receipts. No new validation/test audio or Mac audio transfer.

The pinned worker is byte-identical to the successful pilot. Every account has a successful original pinned runtime receipt. New jobs are CPU only; retain original-owner outputs and verify every mounted hash on reuse. Source/shard support and expected bytes are in `outputs/v16_20261108T162135Z/v21/fgd-dev-audio-distribution-v1.json`.

Next: submit each unique prepared partition once; collect provenance; prepare fixed SonicMaster V/S and latent-saving generation for baselines with current quota, private assets and session feasibility. Generation may support future FGD only after its gates; M1/B1-0 descriptive baseline work is independently authorized. No G2/G3 success, cutoff choice, F0 pass or main-direction switch is inferred.

## 2026-11-10T20:36:37.449834+00:00 — fixed generation pilot prepared

A separately owned seven-clip pilot will retain V/S/Cv and both float16 protocol latents and lossless float32 inference latents, with hashes. It uses the original ten-step Euler settings and only existing pinned model mounts; network model downloads are disabled. The first-seen decoded FLAC receipt is verified before the separate PCM16 baseline export is reused. Seven input-boundary tests pass. Current quota and private-input access must pass before the single T4 launch. Evidence: `outputs/v16_20261108T162135Z/v21/baseline-generation-preparation-v1/receipt.json`. The pilot source will be excluded from subsequent generation owners; no source is generated twice merely for timing.

## 2026-11-10T20:46:20.639374+00:00 — fixed scoring worker prepared

Unchanged M1 (40 steps, loudness/envelope 0.1/0.1) and B1-0 will be compared with X/V/S and clean/Cv on the committed 64-source train-dev cohort. Eight synthetic boundary tests pass: complete source clusters, official-train-only identity, unique generation ownership, no prior scoring, fixed parameters and a fit interface containing only X/V/S. Clean remains scoring-only. Full pinned Mel-SSIM, KL, PQ, CLAP/FAD inputs, attributes, secondary dynamics, ViSQOL and alignment are retained. Source ownership and sealed caches prevent duplicate requests. This is descriptive baseline work under section 5e, not a G2/G3 decision or an FGD gate result. The template is deliberately unlaunchable until the original generation receipts and account/input bindings exist. Evidence: `outputs/v16_20261108T162135Z/v21/baseline-score-preparation-v1/receipt.json`.

## 2026-11-10T20:48:09.366516+00:00 — full train-dev provenance audit PASS

All 64 official-train sources / 448 variants and all 19 degradation labels are covered by five original audio owners, with no duplicate source or stored-shard ownership. 1438 metadata file hashes match. 64 stored shards (17056430504 bytes) were verified remotely against the committed revision/LFS pins; no audio was downloaded to this Mac. First-seen decoded receipts and clean consistency across variants pass. Consumers must still recheck mounted bytes before use. Part4 collection had completed before a local index collision blocked its checkpoint; this audit commits that original result without recollection. Evidence: `outputs/v16_20261108T162135Z/v21/fgd-dev-audio-audit-v1/result.json`.
