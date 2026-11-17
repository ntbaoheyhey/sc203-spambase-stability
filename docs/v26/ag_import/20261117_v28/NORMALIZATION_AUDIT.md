# NORMALIZATION_AUDIT.md

## Audit: `stable-audio-tools` (`VolumeNorm`)
- **Location:** `stable_audio_tools/data/utils.py` ([Line 153](file:///Users/bao/Documents/ChatGPT/sc203/.worktrees/research-v5-panel/.qa/v20c-stable-audio-tools/stable_audio_tools/data/utils.py#L153)).
- **Mechanism:** Uses `torchaudio.transforms.Loudness` for LUFS-based normalization.
- **Clipping Handling:** Implements `self.declip(output)` if `torch.max(torch.abs(output)) >= 1.0` [Line 179].
- **Hypothesis:** The -3dB vs -16dB convention shift mentioned in user prompt may be impacting latent stability if `declip` is invoked frequently due to aggressive gain increases (driven by `self.gain_range`).
- **Conclusion:** Normalization in this repo is dynamic based on target LUFS rather than fixed peak normalization. The "stability threshold" is therefore dependent on the LUFS target and input signal characteristics.
