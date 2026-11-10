# Mel-SSIM validity — v20c

Results pending. Registered support is forty clean official-train sources, all R0–R7 variants/seeds, and fourteen controlled perturbations per source. No official-test outcome selects or tunes a metric. The official Mel-SSIM recipe remains unchanged.

The pinned ViSQOLAudio 3.3.3 binary/model must pass synthetic reference/degradation controls before research scoring. Resample mono mean to 48 kHz with `soxr_hq`; use three equal disjoint crops covering all 1,320,960 input frames and average their MOS estimates. Record resampling/clamping fractions. ViSQOL contains its own alignment, unlike the uncorrected official Mel-SSIM. The separate common-lag Mel-SSIM supplement uses one L/R-shared integer lag within ±2,048 samples.

Report Spearman correlation of Mel-SSIM with ViSQOL, LSD, MR-STFT and PQ over all primary records, over equal source/row means, and for each row pair (pooled source means and paired differences). Correlations are descriptive; repeated outputs from one source are not independent listeners. State metric orientation explicitly. Constant values remain NA.

Sensitivity uses 1/5/20 ms positive shifts; gains ±1/±3 dB; MP3/AAC 128 kbps; low/high shelves ±1 dB; deterministic 40 dB white noise. Compare every metric with the source's own clean reference. Report clipping and retain all sources. Sensitivity to small shifts or gains can reveal a metric limitation, but audibility is not assumed and cross-metric agreement cannot replace a listening study.

Literature basis: full-text verification and links are in `CAUSAL_ABLATION.md`. Namgyal et al. use a different spectrogram recipe and dataset; Chinen et al. explicitly discuss ViSQOL limitations on generative/out-of-distribution audio. Neither establishes validity for this restoration setting.

Final tables and verdict will be generated from the sealed v20c analysis result only.

Setup verification completed before research scoring: both accounts produced identical pinned ViSQOL binaries/models and passed synthetic reference-versus-noise ordering. See KAGGLE_ENV.md and the committed localefix build receipts. This validates the operational setup only, not perceptual validity.
