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

## Shared-stereo delay probe (2026-11-08T18:11:50Z)

A fixed, clean-free correction advanced V by the original mono X–V lag and S by the sum of mono X–V and V–S lags, with identical L/R shifts and zero padding. Rechecking all1400 retained samples left142 flags (3 newly flagged), against14 allowed. This correction is **not adopted**. Original387flags and all original audio are retained. A single shared delay cannot explain the full observed discrepancy. This does not establish the cause of every flag or count as a B1 efficacy test. Evidence: `outputs/v16_20261108T162135Z/alignment-shared-shift-probe/result.json`.

## Controlled CPU-dispatch checks (2026-11-08T18:57Z)

The local Linux x86 image used OpenBLAS Haswell with one thread. Keeping NumPy AVX2/FMA3 gave139/150 KL failures; disabling those features gave137/150. Both retained0/150 SSIM failures. Maximum KL×1000 absolute errors were0.00018274784 and0.00018239021. These controls did not resolve the gate. The baseline result remains a numerical-provenance blocker; neither replacement arithmetic nor a relaxed tolerance is adopted. Evidence: `parity-dispatch-haswell-v2/result.json` and `parity-dispatch-haswell-scalar-v2/result.json` under the current output directory.

## Known-operator validation diagnostic (2026-11-08T19:21Z)

Pinned official-val parameters and the upstream generator identify21 stable shelf/xband EQ operators. Synthetic inverse-identity checks pass42/42. Two synthetic forward checks have correlation lag outside±1 despite no inserted delay line. On the21 real validation V/S pairs, the known inverse-EQ phase reduces coherent phase error in33/42 channels, including8/8 channels of the4flagged files. For those8channels, median error is0.4488rad relative to zero phase and0.1503rad relative to inverse EQ. No clean waveform was read in the real V/S phase comparison. This supports an effect-phase explanation for some lag flags; it does not identify every physical delay, justify a correction, or clear the registered gate. All audio remains unshifted.

Evidence: `operator-provenance-val/result.json`, `operator-source-audit/result.json`, `alignment-eq-phase-val/{records,result}.json` under the current output directory. A separate `PROPOSED_GATE_AMENDMENT.md` is pending explicit user review and is **not active**.

## Separate fixed-baseline PQ audit (2026-11-08T20:23Z)

Released direct resampling was checked on the same50 locked sampleIDs, three branches each. Four of150PQ comparisons exceed the original1e-6relative tolerance (maximum absolute8.583e-6); external PQ parity is FAIL. The historical resampling detour changes PQ by at most0.000264168 on these pairs. No baseline table is replaced and the KL/alignment failures remain. See `PQ_PREPROCESSING_AUDIT.md` and `pq-baseline-audit-v2/result.json`.

## Noninvertible-filter phase reference (2026-11-08T21:01Z)

The earlier phase diagnostic covered 21 stable-inverse shelf/xband filters. A new, separately recorded diagnostic covers all eight remaining known-filter validation cases: clarity, mud and vocal. Their upstream Butterworth/Chebyshev filters have a known forward phase, even though spectral zeros prevent a stable exact inverse. Eight impulse-response versus analytic-response controls passed. The analysis reads only V/S audio, uses the earlier fixed spectral window/coherence/power settings, and excludes undefined transfer phase below a prospectively fixed relative magnitude of 1e-8. It generates no inverse waveform.

The inverse-phase reference reduces phase error in 16/16 examined channels. For the six previously flagged files (12 channels), median error falls from 0.6610 to 0.1077 radians; for the two unflagged files (four channels), from 0.2097 to 0.0508. This extends evidence that intended filter-phase changes contribute to correlation lags. It does not estimate a physical delay or establish that all timing differences are harmless. The microphone cases and the input/VAE flag are not explained by these filters. Original lag counts and the gate remain FAIL; no audio was shifted or excluded.

Evidence: `outputs/v16_20261108T162135Z/alignment-filter-phase-val/{intent,records,operator-controls,result}.json`; exact source hashes match `operator-source-audit/result.json`.

## Shared residual-delay model (2026-11-08T21:14Z)

All29 known-filter validation sources were examined in three fixed windows after87/87synthetic known-delay controls passed. For the10originally flagged sources, median absolute fitted delay falls4.8125→0.5625samples when the expected inverse-filter phase is accounted for. Yet12/30windows still have absolute fitted delay>1sample and5/10sources have window-to-window span>1. This supports a filter-phase contribution without establishing a single fixed physical delay. No dataset clean audio or waveform correction was used. The original cross-correlation count is unchanged; this new estimator does not replace the gate. Full method and results: `ALIGNMENT_RESIDUAL_DELAY.md`.
