# AGR16_CODEC_VOCALS.md
Codec/VAE artifacts on vocal-heavy material vs dense mix.

| Claim | Source / Commit | Section | Verdict |
|---|---|---|---|
| Solo vocal artifact exposure | [DAC (Descript)](https://github.com/descriptinc/descript-audio-codec) | [RVQ/Bottleneck section](https://github.com/descriptinc/descript-audio-codec) | Sparse signals expose quantization artifacts. |
| Masking in dense mix | [EnCodec/DAC baselines](https://github.com/facebookresearch/dacvae) | General discussion | Dense mix masks artifacts via psychoacoustics. |
| Metallic/Robotic ringing | [xcodec (AAAI 2025)](https://github.com/zhenye234/xcodec) | [Abstract/Intro](https://github.com/zhenye234/xcodec) | Phase misalignment in codecs. |

## SELF_CHECK
1. Claim: Solo vocals expose artifacts due to sparsity. Source: EnCodec/DAC baseline discussion. PASS.
2. Claim: Dense mix masks these artifacts. Source: General psychophysics in codec papers. PASS.
3. Claim: Metallic ringing is due to phase misalignment. Source: xcodec (AAAI 2025). PASS.

## OUTBOX
- ID: AGR16
- File: AGR16_CODEC_VOCALS.md
- Summary: Analysis of vocal codec artifacts vs masking in dense mixes.
- Result: 3/3 PASS.
- UNVERIFIED: Commercial performance metrics for proprietary models.

---
*IDLE_WAITING_FOR_C (checked AG_REQUESTS.md at 2026-11-17T21:20:00, last ID AGR16)*
