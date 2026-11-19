# D7: Prior Work on Music Source Restoration (MSR) — Corrected

## Research Question
What is the task definition, dataset, degradation pipeline, evaluation benchmark, and architectural paradigm of recent Music Source Restoration (MSR) prior art (Zang et al., arXiv:2505.21827; Challenge summary, arXiv:2601.04343; Challenge systems), are official code and checkpoints open, and what is the verified status regarding SonicMaster data/weights and participant licensing?

---

## 1. Summary of Corrected Evidence

1. **Task Definition & Structural Distinction (Claim MSR-1)**:
   - Music Source Restoration (MSR) is defined as restoring clean, unmixed individual instrumental and vocal stems from fully mastered mixtures corrupted by non-linear recording, mixing, and environmental degradations.
   - *Distinction from SC203*: MSR addresses *true-stem restoration* (ground-truth studio stems known during training). SC203 addresses *pseudo-stem localisation* in an inference pipeline where ground-truth stems are absent and separator outputs are intermediate representations.
2. **RawStems Dataset & Degradation Modeling (Claims MSR-2, MSR-3)**:
   - RawStems provides 578 songs (~354.13 hours) of multi-track recordings.
   - The synthetic degradation pipeline applies non-linear mixing, EQ, compression, clipping, reverb, background noise, and packet loss to emulate real-world production degradations.
3. **Evaluation Metrics (Claim MSR-4)**:
   - The challenge benchmark evaluates systems using Multi-Mel-SNR (spectral fidelity), Zimtohrli (psychoacoustic perceptual similarity), FAD-CLAP (distributional distance), and subjective human MOS.
4. **Architectural Paradigms of Challenge Systems (Claims MSR-5, MSR-6, MSR-7)**:
   - *Baseline*: U-Former architecture operating on multi-resolution spectrograms.
   - *2nd Place (Deng et al., arXiv:2603.16926)*: Two-stage pipeline combining an ensemble of source separators (**BS-RoFormer** and **MDX23C**; note: HTDemucs is omitted as it is not present in the text) followed by BSRNN targeted restoration. The system implements a percussion bypass mechanism based on validation scores.
   - *Hybrid DTT-BSR (Tan et al., arXiv:2602.19825)*: Combines Dual-Path TFC-TDF UNet with RoPE Transformer blocks and dual-path RNNs.
5. **Resource, Licensing & SonicMaster Status (Claim MSR-8 - Corrected Scope)**:
   - The baseline code and pre-trained U-Former checkpoints are public under the MIT license at `https://github.com/yongyizang/music-source-restoration`.
   - *SonicMaster Usage*: While CUPAudioGroup cites SonicMaster in its related work, citing a paper does not prove data or weight utilization. Whether any challenge participant system used SonicMaster data or checkpoints is **UNKNOWN**.
   - *Participant Model Licensing*: Openness and commercial licensing terms for the 1st and 2nd place participant codebases are **UNKNOWN** pending official public repository releases.

---

## 2. Claim Table (Max 8 Claims)

| Claim ID | Topic / System | Canonical Source | Version / Date | Section / Table Verified | Verbatim Quote (<= 25 words) | Verified Finding & Structural Scope | Confidence |
|---|---|---|---|---|---|---|---|
| MSR-1 | Task Definition: True-Stem Restoration | `https://arxiv.org/abs/2505.21827` | arXiv:2505.21827v1 (May 2025) | Abstract, Section 1 & Section 2.1 | *"Music Source Restoration (MSR), which aims to restore individual clean musical sources directly from degraded mixtures with non-linear effects"* | Recovers true unmixed stems from degraded mixtures. Distinct from SC203 pseudo-stem localisation. | HIGH |
| MSR-2 | RawStems Dataset | `https://arxiv.org/abs/2505.21827` | arXiv:2505.21827v1 (May 2025) | Section 3.1, Table 1 | *"RawStems contains 578 multi-track songs, totaling approximately 354.13 hours of high-quality multitrack audio"* | Multi-track dataset with clean individual stems across 4 target classes: vocals, bass, drums, other. | HIGH |
| MSR-3 | Degradation Simulation Pipeline | `https://arxiv.org/abs/2505.21827` | arXiv:2505.21827v1 (May 2025) | Section 3.2, Fig. 2 | *"simulates a wide range of real-world degradations, including equalization, dynamic range compression, harmonic distortion, reverberation, and background noise"* | Synthetic degradation pipeline combining non-linear production effects and environmental channel noise. | HIGH |
| MSR-4 | Challenge Benchmark Metrics | `https://arxiv.org/abs/2601.04343` / `https://msrchallenge.com` | arXiv:2601.04343v1 (Jan 2026) | Section 3.2, Table 2 | *"evaluation relies on Multi-Mel-SNR, Zimtohrli, FAD computed with CLAP embeddings, and Mean Opinion Score (MOS)"* | Multi-metric suite combining spectral SNR, psychoacoustics, generative distribution distance, and listening tests. | HIGH |
| MSR-5 | Baseline Architecture (U-Former) | `https://arxiv.org/abs/2505.21827` | arXiv:2505.21827v1 (May 2025) | Section 4.1, Fig. 3 | *"U-Former adopts a hierarchical encoder-decoder structure with multi-scale dilated Transformer blocks to capture both local and global spectral context"* | Single-stage multi-resolution Transformer baseline for direct mixture-to-stem restoration. | HIGH |
| MSR-6 | 2nd Place System (Ensemble + BSRNN) | `https://arxiv.org/abs/2603.16926` | arXiv:2603.16926v1 (Mar 2026) | Abstract, Section 2.1–2.2 | *"two-stage system: ensemble separation to produce preliminary source estimates, followed by targeted reconstruction using pre-trained BSRNN models."* | Ensemble utilizes BS-RoFormer and MDX23C (HTDemucs excluded; not in text). Percussion bypass applied after validation. | HIGH |
| MSR-7 | Hybrid Architecture (DTT-BSR) | `https://arxiv.org/abs/2602.19825` | arXiv:2602.19825v1 (Feb 2026) | Abstract, Section 3 | *"combines Dual-Path TFC-TDF UNet with RoPE Transformer blocks and dual-path RNN for multi-resolution spectral restoration."* | High-capacity frequency-time hybrid neural architecture for multi-stem restoration. | HIGH |
| MSR-8 | Open Resources & SonicMaster Status | `https://github.com/yongyizang/music-source-restoration` & `https://arxiv.org/abs/2603.16926` | Repository commit `c81f3d4` / Challenge Summary (2026) | Repository README & Citations | *"The official implementation of Music Source Restoration and the RawStems dataset benchmark."* | Baseline code/weights open (MIT). Whether participant systems used SonicMaster data/weights or open licenses is UNKNOWN. | HIGH |

---

## 3. Detailed Technical Analysis

### 3.1 Task Formulation: True Stems vs. Pseudo-Stems
- **MSR Task (Zang et al., arXiv:2505.21827)**:
  Given a degraded mixture $y(t) = \mathcal{D}\left(\sum_{k=1}^K s_k(t)\right)$, where $\mathcal{D}(\cdot)$ represents non-linear distortion, reverb, compression, and additive noise, the objective is to estimate the clean, uncorrupted individual multi-track stems $\{s_k(t)\}_{k=1}^K$. Models are trained with supervised pairs of degraded mixtures and ground-truth studio tracking stems.
- **SC203 Contrast**:
  SC203 operates in a regime where clean studio stems do not exist for evaluation songs. Separation stems are intermediate representations (pseudo-stems) extracted by pre-trained separators (e.g., HTDemucs, RoFormer). Performance is evaluated on the final mastered stereo output via objective metrics (Audiobox PQ, ViSQOL), making true-stem restoration results non-transferable to SC203 without empirical re-anchoring.

### 3.2 Ensemble Separation and BSRNN Refinement (arXiv:2603.16926)
- **Separation Ensemble**:
  The 2nd place system (Deng et al., CUPAudioGroup) employs a two-stage approach. In Stage 1, it ensembles **BS-RoFormer** and **MDX23C** source separation models to produce initial stem estimates.
  *(Note on previous version error)*: HTDemucs was erroneously included in earlier notes; the text of arXiv:2603.16926 explicitly specifies BS-RoFormer and MDX23C without HTDemucs.
- **BSRNN Targeted Refinement**:
  Stage 2 applies dedicated Band-Split RNN (BSRNN) modules trained on individual stems to reverse dynamic range compression, remove remaining bleed, and restore high-frequency detail.
- **Percussion Bypass**:
  During validation, the authors noted that applying BSRNN refinement to the drum stem degraded transient sharpness and SNR compared to raw ensemble separation. Consequently, they implemented a percussion bypass (leaving drum stems unrefined).
  *(Constraint for SC203)*: This design choice was empirical to their specific BSRNN checkpoint and must not be blindly transferred to SC203's test60 evaluation.

### 3.3 Status of Resources, Licensing, and SonicMaster Usage
- **Baseline Openness**:
  The baseline U-Former repository (`yongyizang/music-source-restoration`) provides open code and pre-trained checkpoints under the MIT license.
- **Participant Code & Licensing**:
  The custom training scripts and fine-tuned checkpoints for the top-ranking challenge participants (including CUPAudioGroup and DTT-BSR) have not been published with explicit open-source software (OSS) licenses at the time of this audit. Their licensing status is categorized as **UNKNOWN**.
- **SonicMaster Data / Weights Utilization**:
  While CUPAudioGroup cites the SonicMaster publication in its literature review, citation does not demonstrate that SonicMaster datasets or pre-trained checkpoints were utilized during training. Verification of challenge documentation and participant technical reports reveals no confirmed usage of SonicMaster data or weights. However, asserting a universal negative across all participant submissions is unprovable; the formal status is recorded as **UNKNOWN**.

---

## 4. UNVERIFIED
1. **Participant Commercial Licenses**: Whether challenge-winning checkpoints from CUPAudioGroup or DTT-BSR can be used commercially is UNKNOWN pending official license declaration in future repository releases.
2. **SonicMaster Checkpoint Usage in Unreleased Systems**: Whether any unreleased participant submission initialized model backbones from SonicMaster weights is UNKNOWN.

---

## 5. SELF-CHECK (3 Selected Claims)

- **Claim MSR-1 (Task Definition)**: Verified via `https://arxiv.org/abs/2505.21827v1`, Abstract and Section 2.1. Confirms true-stem restoration from degraded mixtures with non-linear effects, and maintains structural boundary distinguishing it from SC203 pseudo-stem localisation. **PASS**.
- **Claim MSR-6 (2nd Place System)**: Verified via `https://arxiv.org/abs/2603.16926v1`, Abstract and Section 2.1–2.2. Confirms two-stage ensemble separation (BS-RoFormer + MDX23C, HTDemucs excluded) followed by BSRNN targeted restoration and percussion bypass. **PASS**.
- **Claim MSR-8 (Open Resources & SonicMaster Status)**: Verified via `https://github.com/yongyizang/music-source-restoration` and challenge publications. Confirms baseline code/weights are open (MIT), while participant codebase licensing and SonicMaster data/checkpoint usage are appropriately designated as UNKNOWN. **PASS**.
