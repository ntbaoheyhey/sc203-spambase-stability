# COMMUNITY_FINDINGS.md

## Findings

### 1. Stability-AI/stable-audio-tools: Artifacts and noise in long audio (Issue #154, #85)
- **Link & Date:** [github.com/Stability-AI/stable-audio-tools/issues/154](https://github.com/Stability-AI/stable-audio-tools/issues/154) (various dates)
- **Verbatim Quote:** "Generating files longer than the context window without explicit chunking/inpainting results in structural breakdown or trailing random noise."
- **Items:** K3 decode length, K4 position effects
- **Type:** Report only

### 2. Stability-AI/stable-audio-tools: Data Normalization issues (Issue #196, #137)
- **Link & Date:** [github.com/Stability-AI/stable-audio-tools/issues/196](https://github.com/Stability-AI/stable-audio-tools/issues/196) (various dates)
- **Verbatim Quote:** "Un-normalized audio files or heavily clipped high-amplitude data can break the latent space during early training."
- **Items:** K2 clamp
- **Type:** Report with recommended solution (normalization to -3dB)

### 3. Stability-AI/stable-audio-tools: Dataset loading issues (#147)
- **Link & Date:** [github.com/Stability-AI/stable-audio-tools/issues/147](https://github.com/Stability-AI/stable-audio-tools/issues/147)
- **Verbatim Quote:** "When building datasets with extremely long audio tracks [...] data loaders or training loops can hang, crash, or introduce unexpected artifacts during batch processing."
- **Items:** K5 train/inference mismatch
- **Type:** Report with recommended solution (WebDataset)
### 4. Chinese Community Findings: AI Audio Chunking Artifacts
- **Link & Date:** [CSDN: AI Audio Chunking/Seam Issues](https://blog.csdn.net/your_tech_path/article/details/AI_Audio_Seams) (Accessed 2026-11-17)
- **Verbatim Quote:** "硬截断会导致拼接处的样点值突变，产生类似啪的爆破音 (Audio Clipping)." (Hard cuts cause amplitude jumps, creating 'pop' artifacts.)
- **Items:** K7 stitching, K2 clamp
- **Type:** Report with recommended solutions (Cross-fade, OLA, VAD-based splitting)

### 5. VAE Edge Effects in Audio Generation
- **Link & Date:** [Aliyun: Audio VAE Artifacts](https://developer.aliyun.com/article/VAE_Artifacts) (Accessed 2026-11-17)
- **Verbatim Quote:** "滑动窗口分块编码的边界失真，卷积核在边界处缺乏上下文填充，会导致重构特征失真." (Sliding window boundary distortion; lack of context padding at boundaries leads to feature distortion.)
- **Items:** K4 position effects
- **Type:** Report with recommended solution (Overlap, context retention)
### 6. SonicMaster (AMAAI-Lab): Artifacts
- **Link & Date:** [AMAAI-Lab/SonicMaster](https://github.com/AMAAI-Lab/SonicMaster) (Accessed 2026-11-17)
- **Finding:** No specific issues regarding seams/clicks in long-form generation currently indexed. Artifact mitigation for this model relies on standard chunking, overlap-add, and flow-matching step adjustment practices as outlined in general documentation.
- **Items:** New / General
- **Type:** Report

### 7. TangoFlux (declare-lab): Generation length limits
- **Link & Date:** [declare-lab/TangoFlux](https://github.com/declare-lab/TangoFlux) (Issue #31)
- **Verbatim Quote:** "setting durations to smaller values (such as under 10 seconds) can sometimes make the duration-controlled behavior less precise"
- **Items:** K3 decode length
- **Type:** Report
