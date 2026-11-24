# PQ preprocessing and external parity audit

This is a fixed-baseline diagnostic on the 50 IDs already locked for evaluator parity. No B1 waveform, validation trial or selected configuration was produced. Original run1400 and R2-alt tables remain unchanged. The original parity gate remains FAIL.

The released Audiobox predictor averages stereo channels, then resamples directly from 44.1 kHz to 16 kHz. The historical Mac wrapper first uses librosa/soxr_hq to resample 44.1 kHz to 48 kHz, then passes that mono signal to the same predictor for 48 kHz to 16 kHz. This experiment holds the verified checkpoint, CPU runtime, waveform bytes and original branch lengths constant and changes only this preprocessing path. It does not use the common-prefix crop or any alignment/level adjustment.

| Branch | Pairs / sources | PQ direct minus historical | Descriptive 95% source CI | Max absolute change |
|---|---:|---:|---|---:|
| All | 150 / 46 | -0.000005441 | [-0.000013742, +0.000001089] | 0.000264168 |
| input | 50 / 46 | -0.000016670 | [-0.000028392, -0.000008639] | 0.000193596 |
| vae | 50 / 46 | -0.000009990 | [-0.000019926, +0.000000447] | 0.000127316 |
| sonicmaster | 50 / 46 | +0.000010338 | [-0.000001729, +0.000024835] | 0.000264168 |

The maximum individual PQ change is 0.000264168. On this audited subset, the resampling detour has a small numerical effect relative to the locked 0.10 PQ allowance. That does not establish equivalence on all audio or explain the whole cross-device pipeline gap. The table pools the original audit subset, not a representative estimate of all run1400 variants.

Direct released inference still fails 4/150 PQ comparisons at the original 1e-6 relative tolerance; the maximum external absolute PQ difference is 0.000008583. Across all four Audiobox axes, 21/600 checks fail. This CPU comparison does not isolate CPU versus GPU arithmetic as the cause. Two first-ID controls (input and SonicMaster) are bitwise repeatable at the returned score level, and tensor-input scores exactly match file-API scores. These controls validate those two execution paths only; they cannot turn external failures into PASS.

The model loaded its full verified state dict strictly, in float32 without autocast. Checkpoint, wheel, model configuration and package versions are pinned in model-coverage.json. The initial audit failed before scoring because rich was missing; that FAIL receipt remains. The v2 audit followed a dependency repair and used the unchanged 50 IDs.

Any future permitted comparison should explicitly pin the direct released preprocessing recipe. No existing score is silently replaced. This recommendation concerns implementation fidelity to the released API, not a method choice or relaxation of the pending gates.

Evidence: `outputs/v16_20261108T162135Z/pq-baseline-audit-v2/` and `outputs/v16_20261108T162135Z/pq-audit-summary/{intent,result}.json`. Intervals use 1,000 source-cluster resamples with seed20261108.
