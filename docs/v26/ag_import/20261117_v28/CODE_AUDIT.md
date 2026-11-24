# CODE_AUDIT.md

## SonicMaster (`infer_single.py`)
- **Padding:** [Line 122](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v26/provenance/ag_sources/SonicMaster/infer_single.py#L122) (`torch.nn.functional.pad` zero-padding final chunk) - **SUSPICIOUS**.

## stable-audio-tools (`models/autoencoders.py` & `inference/generation.py`)
- **Zero-Padding:** [Line 114](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa/v20c-stable-audio-tools/stable_audio_tools/models/autoencoders.py#L114) (`_zero_pad_modulo_sequence` zero-padding for sequence length) - **KNOWN**.
- **Chunking/Overlap:** `encode_audio`/`decode_audio` implementation uses latent-level overlap/add (OLA) logic [Lines 1001-1072](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa/v20c-stable-audio-tools/stable_audio_tools/models/autoencoders.py#L1001).
- **Inference Padding:** `inference/generation.py` uses `duration_padding_sec` (default 6.0) for conditioning adjustments [Line 159](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa/v20c-stable-audio-tools/stable_audio_tools/inference/generation.py#L159).

## TangoFlux (`__init__.py`)
- **Resampling:** Basic `vae.decode` usage; relies on `vae.config.sampling_rate`. [Line 58](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/v26/provenance/ag_sources/TangoFlux/tangoflux/__init__.py#L58). No custom chunking/padding logic in the provided inference class.
