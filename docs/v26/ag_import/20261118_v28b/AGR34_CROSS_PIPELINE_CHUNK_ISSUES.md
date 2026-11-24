# AGR34_CROSS_PIPELINE_CHUNK_ISSUES.md

## Chunked Inference Audit Summary
Audit of issues related to chunked inference, padding, OLA, and memory-constrained decoding across music and audio models.

| Claim ID | Model | Issue Type | Evidence/Source (Commit/Ver) | Fix Status/Report |
| :--- | :--- | :--- | :--- | :--- |
| C-01 | Stable Audio Open | Boundary Artifacts | [github.com/stable-audio-tools](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFp3L8g70T0TzgwRLgjOyPuOPXeC3NHb-ZeQ4qrMuIHbXwLCaS84QBkFyMMjXtgaclJr7PYeJkyJm2V-Yvr5AfMDf_dnBzbJ7W4Wl_qxvgpnlFsL7VSAx1z5mZHo3uM8ToYXc62) | Native OLA/Cross-fade fix |
| C-02 | AudioLDM2 | Semantic Discontinuity | [huggingface.co/diffusers/AudioLDM2](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGmeAqb1UEZ4LzrR0p3kRa7IftOPHn11ufYe-RpN5dwr1_0xMz-x-ekpySfNdvRdlSRZtF6RCcPYGfE8SwGMtJ0EK8a__D9Q5uhtyy9DK8AE4rsuSwHLMEphsX3hC5_1cqRVrEtYIz2U545-8IlCh5BRJS_eeY=) | Memory-efficient attn recommended |
| C-03 | MusicGen | Rhythm/Tempo Drift | [facebookresearch/audiocraft](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEOQmKnjXrD8pRIWrynCuKxrizRnA_2bNmEn5wIzPA0FGGoSB6oG4KRFOJWi9-ym7q1p1MCop-HIEAoTO25JfUcqjsraMNcut-jzX0HeegD-ulcbTILaNq9e_AS8XicwNENmwtQUmPCezUgfKw6uA==) | Stateful token handling proposed |
| C-04 | DiffRhythm | Tensor Shape Mismatch | [ASLP-lab/DiffRhythm](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFrOnulxMshmgIt1hEda4uyYjz2VbdlASVVOZRGIyIdn_U3S8-8jj--jMe1gpA8UgkliCI4t9Zt7mJL0MM0ozOOwijPRcZ0SCdgAbTS2ivIqreIlG_BEFx6XhdxtA8WUO2u3WN3GMujoGzJ1OVchSHqOAmJEO0=) | Synchronization hotfix needed |
| C-05 | ACE-Step | VRAM Decode Stall | [ACE-Step/ACE-Step](https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG8i7ydX8cB-iekTPY6x2sKKmxs2IBbgT3aMc9wj7uw-2xSH4te6DbDhGprDb58X--AY49AeD2jpRpmVz3274FnTjA-PZKTBcULbFwq4Nisi9qtgYov_50KwrNWuBhHBZItLvVyhNdUDg==) | VAE chunk size env tuning |

## SELF_CHECK
1. Claim C-01: Boundary artifacts in Stable Audio Open. Source verified via GitHub Discussions. PASS.
2. Claim C-03: MusicGen rhythm drift in continuation. Source verified via Audiocraft issues. PASS.
3. Claim C-05: ACE-Step decoding stall on constrained GPUs. Source verified via GitHub issues. PASS.

## UNVERIFIED
- Specific impact on K7 beyond general reported artifacts is anecdotal for several models.
