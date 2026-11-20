# Independent fixed-TRAIN pipeline feasibility

No dev/confirm, method search or C2 outcome access under N. These pipelines use only the existing two TRAIN sources1430325/1622914. They are implementation checks without quality selection.

## SEP_BSR candidate1
Use public HTDemucs4.0.1 htdemucs checkpoint955717e8-8726e21a.th (SHA8726e21a993978c7ba086d3872e7608d7d5bfca646ca4aca459ffda844faa8b4) and the already pinned MSRKit vocal BSRNN. Separator forward uses author default shifts1, split=True, overlap0.25, model-default segment and source CLI normalization; RNG seeds0, one visible T4. This baseline separator setting is separate from the locked evaluation extractor's shifts0 and never changes that extractor.

Input is X's1320960-frame stereo44.1kHz prefix. Keep native vocal v; a=X-v. Apply unchanged BSRNN FP32 to v after the already declared44.1-to48kHz resampling, convert its prediction back to44.1kHz and trim only resampling excess. Reject short output; never pad. Final full mixture is restored_vocal+a. Preserve a separator-only identity control v+a and FLOAT exports. The identity tolerance1e-6 is an algebraic control, not quality. No gain matching, hard clipping, rescaling, blending search, finetuning or stem selection.

This native-tensor composite is a C4 vocal-only adaptation of the published separate-then-restore idea. It differs from the full CUP ensemble/eight-stem submission and from standalone Demucs CLI output serialization/rescaling. It consumes one fixed pipeline configuration and retains the maximum3 published-configuration budget. Source/default/license evidence: Demucs v4.0.1 README/LICENSE and separate.py; msr_bsrnn_pins.json; separator_pins.json. Runtime/weight license declaration is the official Demucs repository MIT license, with no distinct checkpoint card observed.

## POST candidate2 input binding
Use Apollo's already registered published6s/1s overlap/1s context/batch2 FP32 profile, unchanged source/weights and seed0. Feed the exact saved H1 P5 waveform for each source, pinned in parity_source_0/1.json, instead of damaged X. This is the post-decoder adaptation; retain parent source_ref/path/hash and the before-filter artifact. No new Apollo parameter candidate, model selection or quality metric. Existing C1 P5 waveforms establish only this input binding, not independent reproduction of the complete upstream SonicMaster CLI.

Pass requires both sources complete and finite, declared output frames/channels, exact FLOAT export, source/weight/settings hashes and GPU/runtime receipts. Preserve failures. No published-benchmark numerical reproduction, whole E1 admission or positive scientific comparison is inferred.
