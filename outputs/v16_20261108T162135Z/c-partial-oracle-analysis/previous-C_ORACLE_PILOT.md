# C-oracle: operator feasibility checked; restoration pilot not scored

Status at 2026-11-08 19:19Z: **partial diagnostic, not a method result**. The official-val metadata contains real degradation parameters, but these do not specify a fully invertible audio-generation process. The baseline evaluator parity gate remains closed, so no new C branch was scored and no oracle-versus-SonicMaster improvement is claimed.

## Verified data and source

All 64 generated validation sources now have metadata read from SonicMasterDataset revision `04cc0dd51ff748b41373308d9ee152796c840233`. Each ID, source, split and prompt was checked against the generation manifest. The read fetched 5,078,060 metadata bytes and no new audio. No official-test data was used in this diagnostic.

The upstream generator at commit `ab32b2d456e461b6bbc188d666caf2eabefa2f31` was read: [degrade_final_chunks.py](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/degrade_final_chunks.py), [deg_functions.py](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/deg_functions.py), and [compressor.py](https://github.com/AMAAI-Lab/SonicMaster/blob/ab32b2d456e461b6bbc188d666caf2eabefa2f31/dataset_scripts/compressor.py). Exact downloaded bytes match all three upstream Git blob IDs. The diagnostic's first copies differed only by one terminal newline; full AST equality was verified, and those original inputs remain unchanged.

The generator removes channel DC before and after the effect chain. For effects without an Amplitude label, a peak above one triggers a randomly chosen normalization target between 0.80 and 1.00. The output metadata stores effect parameters and hidden clipping, **but not that normalization factor or the removed DC values**. A volume degradation itself includes peak normalization. Mono collapse, clipping and some filters also destroy information. Named microphone/reverb IRs are not supplied by these metadata fields alone.

## Bounded operator diagnostic

The validation cache contains 32 EQ and 32 Dynamics samples, all single degradations. This is a coverage limitation: it does not establish behavior on volume, stereo, reverb, clipping or combinations. No router may infer an evidence-backed gain for an unseen type from this cache.

| Validation label | Sources |
|---|---:|
| comp / punch | 24 / 8 |
| xband / mud / warm / bright | 6 / 4 / 4 / 4 |
| vocal / mic / dark / boom | 3 / 3 / 3 / 3 |
| clarity / airy | 1 / 1 |

For 21 shelf-EQ or xband samples, filter sections were captured from the unchanged upstream function ASTs and inverted by reversing the section order and swapping numerator and denominator. Every inverse was checked for stable poles. On white and coloured synthetic stereo signals, **42/42 inverse-identity controls passed** at maximum absolute error below `1e-8`. These controls validate the operator implementation; they do not measure a restoration method on dataset audio.

For the same 21 samples, a forward-only check applied the known effect to the clean validation audio, including the generator's DC operations and without fitting any gain or delay. Nine samples required no random normalization and matched the observed input to about half a PCM16 quantization step. Twelve triggered the normalization branch, whose scale is absent from metadata. No target-derived scale was inserted to improve that match. Forward reconstruction is evidence for the generator trace, not permission to use clean audio at deployment.

Two of the 42 synthetic forward controls had cross-correlation argmax outside ±1 sample even though the only transformation was a known stable EQ with **no inserted delay line**. This demonstrates that correlation lag can reflect filter phase and signal spectrum. It does not establish the cause of every real V/S lag, and does not clear or relax the registered Step0 gate.

## What the oracle can and cannot establish

A future shape-only oracle could invert a known stable EQ while retaining the unknown output scale. It would need to be labelled partial and evaluated with level-sensitive metrics as well as scale-invariant fidelity. A clean-fitted gain would instead be an additional target-informed upper bound, not an inverse available from metadata. Neither has been scored here.

An exact full-level oracle for all effects is not available from `specifics`/tracking alone: normalization, removed DC, quantization, missing IR bytes and noninvertibility remain. Do not interpret this as evidence against parametric hybrids. Their usefulness requires a separately specified uncertainty/level model and actual validation results.

Next permissible action is to resolve evaluator parity, then predefine a bounded validation-only partial oracle with all exclusions and normalization assumptions recorded before scoring. C remains subordinate to the B1 core; no new GPU hours or training were used.

Evidence: `outputs/v16_20261108T162135Z/val64-parameters-headerfix/result.json`, `operator-provenance-val/{intent,records,result}.json`, `operator-source-audit/result.json`; implementation `scripts/v16/operator_provenance_val.py`.
