# MSR CLAP contract — before runtime controls
NOT_VALIDATED; no dev/confirm admission or published-score reproduction claim.

Use transformers4.57.1 from the existing C1 wheel lock; laion/clap-htsat-unfused revision8fa0f1c6d0433df6e97c127f64b2a1d6c0dcda8a, Apache-2.0 model card. Pin every model/config/tokenizer file in msr_clap_pin.json, including the614525833-byte checkpoint SHA1cd3c601bc4afe0fa87be3de4c13dd2cfadd249fac1e29acf74a9b296c3219bb. Download and rehash weights only on Kaggle.

MSRKit's function creates one embedding for each stereo channel. Its processor call passes padding=True; at the pinned transformers version this selects zero padding for short clips, overriding the stored repeatpad string. Longer clips use a random10-second crop. Preserve that arithmetic and record synthetic padding and crop boundaries; it is model preprocessing, never evaluated waveform support padding.

C4 fixes the random crop prospectively: NumPy seed is the first four SHA256 bytes, big-endian, of UTF-8 C4-MSR-CLAP-v1|source_id. Reset and restore the RNG for each source processor call; the left/right channels are passed in that order. Arm and waveform hashes are excluded from the seed so matched arms use the same crops. Require paired support before FAD. This deterministic policy and explicit44.1-to48kHz conversion are declared differences from the unseeded MSRKit CLI, not challenge-era parity.

Same channel count throughout a cohort; exactly one record per source/channel, no silent drops. Complete matching source membership, model revision, crop/support, embedding and preprocessing IDs are mandatory. A single stereo clip is not a cohort. Use the unchanged MSRKit covariance/sqrtm function, including its real-part policy; retain negative numerical residues rather than clipping them. Flag cohorts with no more samples than512-dimensional embeddings.

Fixed TRAIN1430325/1622914 C/X inputs only for controls: repeatability, original-function embedding max absolute difference<=1e-6 on identical48kHz FLOAT bytes/seed, self-FAD absolute<=1e-4, finite paired output, single-clip exclusion and missing/duplicate channel rejection. These are technical controls, not scientific margins. Two-source FAD cannot establish baseline quality or published benchmark reproduction. Full cohort parity and C3 audit remain required.

Sources opened: [MSR model card](https://huggingface.co/laion/clap-htsat-unfused); [transformers CLAP documentation](https://huggingface.co/docs/transformers/model_doc/clap); exact4.57.1 feature extractor retained under vendor/transformers with its license and source hashes. C1's lukewys CLAP is a distinct representation and keeps a distinct ID.
