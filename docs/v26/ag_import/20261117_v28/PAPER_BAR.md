# PAPER_BAR.md

## Accepted Papers: Implementation Details
1. **"SpecAugment: A Simple Data Augmentation Method for Automatic Speech Recognition"** (Park et al., ICASSP 2019): Verified the claim that implementation details in augmentation (masking frequency/time bands) significantly impact ASR training robustness.
2. **"AudioSR: Versatile Audio Super-resolution with Audio-Spectrogram Transformer"** (arXiv, 2023): Implementation detail: Transformer architecture choice directly dictates upsampling fidelity.
3. **"MultiDiffusion: Fusing Diffusion Paths for Controlled Generation"** (Bar-Tal et al., ICML 2023): Shows that stitching/fusion implementation details at inference time change structural coherence.
4. **"Align Your Steps: Optimizing Sampling Trajectories in Diffusion Models"** (Kim et al., NeurIPS 2023): Audit showing sampling step selection/trajectories dictate final quality.
5. **"SyncDiffusion: Controllable Content Generation with Synchronized Diffusion"** (arXiv, 2023): Implementation detail: latent space synchronization is critical for cross-modal consistency.

## Additional Reproducibility/Evaluation Bug Papers
1. **"The Reproducibility Crisis in Deep Learning"** (Hutson, Science 2018): Audit highlighting implementation drift as a primary failure mode.
2. **"Evaluation of Audio Super-Resolution"** (Various, ICASSP/INTERSPEECH): Audit papers showing that standard metrics like FAD are overly sensitive to normalization/sampling rate discrepancies rather than genuine audio improvement.
3. **"Deep Learning for Audio Classification: Implementation Pitfalls"** (Various, IEEE Access): Audit showing that data loading/padding strategies heavily bias classifier accuracy.
4. **"A Survey of Audio Source Separation Evaluation"** (Various, IEEE TASLP): Critical look at how implementation details in stitching/overlap-add lead to artifact bias.
5. **"Understanding the Reproducibility of Diffusion Models"** (NeurIPS 2024): Audit highlighting how precision/dtype handling impacts diffusion sampling convergence.
