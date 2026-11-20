# MSR extension contract — written before remote tests
Status: NOT_VALIDATED. No C2 method scores or confirm data used.

MMSNR uses the unchanged multi_mel_snr function from MSRKit commit70b715d9f543993d458a6f5fa1600c8b9b2b1c35 (MIT), source SHA256 f4df618294a500a9331e8e6b3e14db03ae9d0a705e417b606cec786fb683f348. Pin the exact torch/torchaudio runtime through the existing C1 offline bootstrap and record versions. Input is mono or stereo, channel first, finite float32; support must match before resampling. Preserve channels; no downmix.

Resample explicitly once to48kHz with torchaudio sinc_interp_hann, lowpass_filter_width6, rolloff0.99. Reject support<=2048 samples. This fixes the author's CLI loader that ignores sample-rate mismatch; it does not alter metric arithmetic. Average original per-channel scores, including its scale-invariant gain normalization. No clipping or gain fitting outside that formula. Exactly silent reference channels yield explicit UNDEFINED_SILENT_REFERENCE, never zero or a dropped pair.

Synthetic tests protect antiphase stereo, deterministic self-reference/noise order, explicit44.1-to48kHz resampling, nonfinite/short/mismatched inputs and FAD single-clip exclusion. Self-reference MMSNR is finite because the original function uses epsilon; report the observed value as an implementation floor, not a perceptual ceiling. Tests run only on Kaggle.

FAD requires separately pinned transformers laion/clap-htsat-unfused embeddings, one row per stereo channel, complete paired source membership, and a cohort. The source-exact covariance function is retained but embedding/cohort parity is NOT_VALIDATED. A single stereo clip is not an eligible FAD cohort despite producing two embeddings. Small cohorts relative to embedding dimension are flagged; no FAD selection gate until C2 preregistration and C3 review.

Zimtohrli remains NOT_VALIDATED. Current upstream setup declares pyohrli0.2.1; challenge-era revision is not established. Raw distance and any mapping must have distinct IDs. Do not substitute current upstream scores for challenge-published scores.
