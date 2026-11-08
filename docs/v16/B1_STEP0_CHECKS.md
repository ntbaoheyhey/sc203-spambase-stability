# B1 Step 0 checks — BLOCKED

Verified at 2026-11-08T17:47:35.766542+00:00. All 1400 original samples retained. No B1 metrics or selection.

## Format and VAE path

All branches: stereo 44.1 kHz PCM16. X/C have 1,323,000 frames; V/S have 1,320,960. The committed support amendment uses prefix 1,320,960 for Step0. Original WAVs remain unchanged.

The pinned GPU inference uses VAE encode.mode() for both V and SonicMaster conditioning. One official-val file on MPS gives identical mode latents/decodes for seeds 0/0/1; sample() changes with seed. This establishes the checked path, not all-device bitwise equivalence.

## Alignment

387/1400 files have at least one original channel/pair lag outside ±1 (or silent/edge). Limit is 14/1400. Gate FAIL.

| Pair | Any channel >1 | L/R gap >2 | No shared shift satisfying mono/L/R ±1 | Varying local-window lag |
|---|---:|---:|---:|---:|
| input_vae | 11 | 3 | 5 | 1090 |
| vae_sonicmaster | 377 | 89 | 106 | 990 |

Different channel or window argmax lags do not alone identify physical delay. A shared shift cannot satisfy every original lag when its interval is empty; no independent channel correction is applied.

A per-channel shift would change stereo timing. It is not silently treated as a format repair. No threshold was relaxed and no difficult sample removed. A defensible alignment protocol still needs to be demonstrated.

## Mechanism (existing signals only)

| Contrast | Mean mel-SSIM or delta | 95% source CI |
|---|---:|---|
| sonicmaster_vae | 0.704738 | [0.695809, 0.713455] |
| sonicmaster_input | 0.558255 | [0.550381, 0.566161] |
| vae_input | 0.654759 | [0.647468, 0.662213] |
| sv_minus_sx | 0.146483 | [0.141654, 0.151297] |

S is closer to V than X on 99.07% of samples. Spectral similarity supports a descriptive shared-codec hypothesis; it does not prove multiplicative cancellation or B1 efficacy.

## Baseline evaluator parity

Kaggle CPU: 50 samples / 537 checks; failures by metric: {'kl_x1000': 139}. Max KL×1000 absolute difference 0.0001834630966. The locked 1e-6 relative gate remains FAIL.

Package versions match the original reported versions. Function ASTs match for the metric functions; the source-file byte difference is in top-level print encoding, not the computed metric. Float32 mean/log/FFT/BLAS behavior remains a candidate cause, not a verified attribution. No replacement metric or numerical correction has been authorized by this diagnostic.

Evidence: `outputs/v16_20261108T162135Z/step0-summary/result.json`, `lag_diagnostics.csv`, `mechanism.csv`; `step0/result.json`; `vae-mode-check/result.json`.
