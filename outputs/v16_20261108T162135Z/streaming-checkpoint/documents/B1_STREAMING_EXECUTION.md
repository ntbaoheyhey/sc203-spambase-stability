# Bounded fixed-branch rendering and exact storage

Verified 2026-11-08 21:49Z. **No official B1 rendering, scoring, selection or GPU launch.** The original alignment and external KL/PQ gates remain enforced. The protocol amendment and its PQ addendum still need an explicit answer.

The new `scripts/v16/b1_streaming_render.py` processes one sample at a time. It checks the four touched source files against their pinned SHA256 before and after reading; it does not repeatedly scan every audio file in the cohort. The sample's X/V/S enter the fixed formulas, while clean is read separately afterward for its common-prefix reference. Baselines already on the committed support reuse their exact files. Common-prefix copies are shared by original content hash. Every new branch retains its exact pre-clamp waveform and the clamped PCM16 export. There is no channel shift, gain normalization, source removal or formula change.

The process holds one writer lock and binds the manifest, support, transformation sources and package versions. On resume it verifies completed PCM files and compressed pre-clamp archives without rerendering. An unresolved output intent stops that path rather than replacing its files. Before each archive and PCM write it retains 15 GiB of headroom. A failure leaves evidence intact and never silently skips a sample or substitutes a different method.

## Exact compact representation for three controls

The original PCM16 samples are integers times 2^-15. Three fixed comparison waveforms therefore remain on exact binary grids:

| Branch | Exact integer form | Maximum integer magnitude |
|---|---|---:|
| 0.5 blend | (qx + qs) × 2^-16 | 65,536 |
| Residual 0.25 | (4qs + qx − qv) × 2^-17 | 196,608 |
| Residual 1 | (qs + qx − qv) × 2^-15 | 98,304 |

All are below float32's exact-integer limit of 2^24. `lossless_dyadic_archive.py` uses float32 storage **only if converting back reproduces every original float64 bit**. The original float64 NumPy serialization hash is checked after decompression. Ineligible values are rejected; there is no approximation or quantization. Actual rendering and PCM export still receive the original float64 array. Both B1 variants and blend alpha=0.1 always retain float64 storage.

## Verification and limits

The initial integration run failed because its test passed a metadata wrapper instead of its `rows` array. The original FAIL, source and registry line remain. With the correct schema, 58/58 controls passed using the original storage. After exact dyadic storage was added, 61/61 passed. The latter covers all nine branches for two previously generated signals, bit-identical PCM and original pre-clamp arrays, per-sample hashing, baseline reuse, prefix sharing, writer exclusion, input/archive corruption, disk exhaustion and interrupted intents. No model or metric was called. The short-fixture process peak RSS was 279,969,792 bytes; this is not a measured 30-second music memory bound.

The metadata-only capacity audit now bounds the complete fixed test at **175.41 GiB**, including incompressible gzip overhead, new PCM files, 1,599 unique trimmed references and conservative metadata slack. With **217.86 GiB** free at that snapshot and 15 GiB reserved headroom, it fits with **27.45 GiB** remaining. This uses no assumed music compression ratio. Each actual write must still recheck capacity, because another process can consume disk space.

Full validation search storage is still unresolved: retaining two arbitrary float64 variants for all 150 × 64 candidate/sample combinations has a conservative bound of **477.22 GiB**. The test-capacity improvement does not authorize fewer source folds, dropping samples, deleting old outputs, enlarging GPU permissions or changing trial allocation. Selection planning must handle this separately before an actual search.

Evidence: `outputs/v16_20261108T162135Z/b1-streaming-render-controls/{result.json,source_at_failure.py}`, `b1-streaming-render-controls-v2/{result.json,renderer_at_pass.py,test_at_pass.py}`, `b1-streaming-render-controls-v3/{intent,records,result}.json`, and `streaming-capacity-audit/{intent,result}.json`.
