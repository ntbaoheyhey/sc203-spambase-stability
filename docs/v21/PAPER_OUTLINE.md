# Paper outline — outcome-contingent research plan

Prepared from the completed scoped literature review; no main-direction switch or publication is authorized. The final title and claims must follow complete train evidence.

## Working question

Where does structural fidelity change in latent music restoration, and can useful input information be retained without restoring the degradation? Separate reconstruction, generator changes, representation/framing, prompt interventions and metric sensitivity.

## Abstract slots

1. Context: text-guided music restoration through a compressed waveform representation.
2. Diagnostic design: source-clustered train interventions R0–R7, common metric runtime, controlled perturbations and codec comparisons.
3. Result: use the completed 100-source registered analysis from `docs/v22/PHASE_R_FINAL.md`: codec share 97.869939% [97.195972, 98.458065], CODEC_G2_ALLOWED, H1 supported and H2–H4 effect gates not met. Keep the original forty-source sensitivity and codec comparison separate.
4. Method, only if supported: frozen-decoder adaptation conditioned on X with a fixed prompt router, zero initialization and an exact off path.
5. Outcome: distinguish oracle feasibility, real-latent restoration and all failed gates. No untested fresh-test efficacy claim.

## Introduction

Motivate the mismatch between structure-sensitive metrics and perceived restoration without asserting that either is wrong. State the observed clean roundtrip as a reconstruction point, not a universal decoder bound. Proposed contributions must be limited to what the completed experiments establish: a controlled diagnosis, an evaluated audio adaptation if gates pass, and an auditable evaluation protocol.

## Related work

Use RELATED_WORK.md and the opened-source ledgers in `docs/v22/RESEARCH_v22.md` and `docs/v23/RESEARCH_v23.md`. Credit DisCoder (ICASSP 2025) as the closest audio input-feature-skip/decoder-adaptation precedent and AudioGAR as the generation-aware decoder fine-tuning precedent. Credit StableSR/PGSR for decoder feature injection, PIRA for an audio residual adapter, Music2Latent for multiscale latent conditioning, and LatentFlowSR for noisy-latent training and low-band replacement. Distinguish latent-generator conditioning in DiTSE/AudioLBM from an independent input path into the decoder. The unproven combination is degraded-input conditioning plus a prompt-derived per-degradation gate in a frozen text-guided restorer, with a causal codec-bottleneck analysis. No first-ever decoder-conditioning or decoder-fine-tuning claim.

## Data and protocol

Use only SonicMaster. Show the official-train cohort exclusion graph, metadata audit, revision/LFS provenance, first-seen decoded identity, all source counts and all 19 types. State that dev gates measure a fixed recipe; fgd-select chooses settings. Keep historical descriptive official-test results in a separate appendix with no decision arrows. Explain common frame support, stereo handling, PCM versus float controls, cache ownership and why repeated deterministic seeds are not independent observations.

## Causal study

Present R0–R7, paired source bootstrap and H1–H4 Holm correction. Show original versus aligned Mel-SSIM, R0/R2 ViSQOL, codec comparators and controlled shift/gain/EQ/compression sensitivity. Report latent distances and deterministic R3 replication. Explain each scientific branch and any registered extension without post-hoc threshold changes.

## Conditional method and experiments

The codec branch has opened F0 feasibility, with all subsequent gates retained. Define F_m=F_d+w g(prompt) A_m(X,F_d), the frozen modules, prompt ambiguity, clean target and reliability augmentation. Separate F0 noisy E(C) from F1 predicted latents; detail sigma, losses, sample selection, checkpoints and compute. Compare mandatory matched DFT, no-gate/oracle-only controls, strength settings, low-band replacement, M1 and B1-0. Add the W.3 DisCoder-style `FGD-encoder-X` feature-skip ablation with frozen Oobleck encoder features replacing the waveform branch and matched active capacity; report differences from original DisCoder. Show the X/S blend frontier, all 19 types, perceptual proxies and useless-input sanity failures. If a gate fails, report the negative result; do not present a trained final system or treat a no-X control pass as an automatic main-method switch.

## Figures and tables

1. Frozen backbone and explicit independent X path, labelled as preparation until trained.
2. Complete train intervention chain with source intervals.
3. Mel-SSIM versus ViSQOL clean-codec contrast and sensitivity, with caveats.
4. Codec comparator reconstruction without compatibility claims.
5. F0/F1 gate table and all 19 types only if run.
6. Logged runtime by account and failure/recovery/provenance ledger.

## Limitations and reproducibility

One dataset, limited source support, deterministic seeds, objective perceptual proxies without listening validation, waveform/latent alignment, prompt ambiguity, noisy-oracle mismatch and training compute all limit the claims. Include code/config/data pins, source-level uncertainty and unsuccessful attempts. A/A* suitability is a research objective, not an acceptance prediction. F2 ends at a committed preregistration; fresh-test scoring and publication require separate authority.

## 2026-11-11T01:09:23.131875+00:00 — sealed forty-source evidence update

Verified local evidence: `outputs/v16_20261108T162135Z/v21/phase-r-final-v1/analysis.json` (SHA256 `87fdaf7ec50385cb66584f376b700c53d4f960c3803dbc078c010f0067eab334`), accessed 2026-11-11; original 40-source audit PASS. The completed initial cohort supersedes the earlier pending-result wording; the registered 100-source extension remains unfinished. No test result, new metric request, or repeated statistical analysis was used.

The abstract may now report the completed initial train cohort descriptively: X=0.761023, V=0.532584, S=0.609379, Cv=0.652537; clean-codec ViSQOL change -0.710025. Mark these as the initial 40-source study and the registered extension as ongoing. Report the H1 supported / H2-H4 effect-threshold distinctions and retain the original 40-source record in a separate table after the extension. Do not describe the pending 100-source decision or any F0/F1 outcome as complete.

Figures from the sealed original analysis are in `outputs/v16_20261108T162135Z/v21/sealed40-research-update-v1/figures`. They reuse the existing 95% source-bootstrap intervals and preserve the distinction between descriptive reconstruction comparisons and downstream latent compatibility. They require visual QA before inclusion in a final manuscript.


## 2026-11-12 primary-literature update

The full-text follow-up in `docs/v23/RESEARCH_v23.md` adds LOUDAR as prior work on codec-limited restoration and objective/listening disagreement, and NPU-ASLP as a distinct spectral restoration comparison. Neither is an identical FGD method. Keep the component-share claim specific to the registered SonicMaster intervention and preserve the matched decoder, copying and listening controls. No new experiment or switch follows.
