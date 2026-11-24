# B2: input-conditioned decoder design, not trained

This is the design-only WS6 deliverable. B1 remains the priority. No B2 training, inference experiment, restoration score or GPU allocation is authorized by this document. The recommendation in `NOVELTY_AND_DIRECTION_DECISION.md` still applies: a B1-learned validation win and the stated budget conditions must precede any B2 training decision.

## Verified base architecture

SonicMaster uses the frozen `AutoencoderOobleck` from Stable Audio Open, checkpoint revision `f21265c1e2710b3bd2386596943f0007f55f802e`. It maps stereo 44.1 kHz audio through encoder strides `[2,4,4,8,8]` to 64 continuous latent channels, 21.5332 latent frames/s. The checked inference path uses the posterior mode. A 30-second input produces 645 latent frames and 1,320,960 decoded frames; common support must remain explicit.

Static construction on PyTorch meta tensors counts 156,112,514 parameters: 77,989,888 encoder and 78,122,626 decoder. Float32 base weights occupy 595.52 MiB before runtime overhead. No audio was loaded and no device memory was allocated for model activations in this accounting. The locally installed diffusers version is 0.30.0; all constructor and method ASTs were compared with the official v0.35.1 Oobleck file and match. Package-version identity is not claimed.

## Proposed adapter

Freeze the encoder and the original decoder weights initially. Capture encoder features of degraded X at each matching resolution. At each of five decoder stages, add a trainable residual projection of the corresponding X feature, gated by the latent edit `z_restored − E(X)`. Initialize the last residual projection to zero so that the adapter initially reproduces the frozen decoder. The edit gate must be evaluated for bypassing unwanted input degradations; zero initialization alone does not prevent that failure after training.

| Decoder stage output | Frames at common 30 s support | Source encoder feature |
|---|---:|---|
| 1024 channels | 5,160 | encoder block 3 |
| 512 channels | 41,280 | encoder block 2 |
| 256 channels | 165,120 | encoder block 1 |
| 128 channels | 660,480 | encoder block 0 |
| 128 channels | 1,320,960 | encoder input convolution |

One candidate uses a rank-32 `1×1` projection C→32→C at each stage and a 64→C edit gate after deterministic interpolation to that resolution. Including biases, these projections and gates total **266,400 trainable parameters**. This is architecture accounting, not a selected hyperparameter or a measured model. Any extra temporal layers, normalization or prompt conditioning changes that count and requires a new config/receipt.

Joint L/R features are retained. Independent channel time shifts and per-channel gain normalization are prohibited as invisible preprocessing. Training and evaluation must preserve the mastering-level task and stereo cues.

## Data, losses and mismatch

Use only the official SonicMaster train split. Cache deterministic `E(X)` and `E(C)`/decoded features as needed, with dataset/checkpoint hashes and an append-only registry. The proposed ideal-latent training input is `E(C)` instead of a sampled restored latent, paired with degraded input features. It avoids flow sampling during training but creates a distribution mismatch with real SonicMaster outputs. That mismatch is an explicit hypothesis to test on official validation using real restored latents; it cannot be hidden by selecting on run1400 or the 474 official-test sources.

The proposed loss family combines rendered-waveform MR-STFT magnitude losses in L/R and M/S, level error, and reconstruction consistency. Phase or correlation terms should be evaluated for stereo/time sensitivity, as discussed in Back to Ear. Any weights, crop policy, adapter rank, checkpoint and stopping rule must be chosen by source-separated official validation, recorded with importance analysis when tuned, and frozen before a selected test score. PQ is an independent guard, not a sole training objective. Include no-edit identity and edit-preservation checks; explicitly compare S, B1, additive residual and trivial blending.

Required ablations are the same decoder without skips, ungated input skips, edit-gated skips, and ideal-latent versus real-S validation behavior. These are a design proposal, not permission to exceed the v16 GPU allowance.

## T4 16 GB estimate and limits

The five matching feature maps alone total 614.77 MiB in float16 for the full 29.954-second support. This excludes all internal residual-unit activations, duplicated encoder features, decoder backpropagation, convolution workspaces and allocator overhead. Freezing decoder weights does **not** eliminate gradients through decoder activations when an earlier adapter is trained. Full-length training is not established to fit a T4.

A planning crop is 90,112 central frames (2.043 s, divisible by 2048), with 16 latent frames of context on each side, totaling 155,648 input frames (3.529 s). The same five maps then total 72.44 MiB in float16. The context size is motivated by Stable Audio Open's chunk discussion but is not a verified boundary guarantee for this modified decoder. Profile actual forward/backward peak allocation and boundary equivalence before proposing a batch size or training duration. No multiplier of these tensor sums is claimed as a measured peak-memory estimate.

Adapter weights, gradients and two float32 Adam moments add roughly 4.1 MiB for 266,400 parameters, excluding master-copy details. The frozen base and activations dominate. The static plan is plausible for short crops, but T4 feasibility and steps/hour remain **UNVERIFIED**. New T4 cost in this design work: **0**. Do not train B2 in v16 solely because F4 exists; it also requires a B1-learned validation win.

## Prior work and defensible scope

Zhu et al., *Designing a Better Asymmetric VQGAN for StableDiffusion* (2023), conditions the decoder on an unmasked source image; it directly pre-empts a general input-conditioned decoder claim. Evans et al., *Stable Audio Open* (2024), already studies codec reconstruction and frozen-encoder decoder training. Wang et al., *Back to Ear* (2025), studies high-fidelity music VAE design and phase/spatial losses. Full citations and read sections are in `LIT_REVIEW_v16.md`.

The possible contribution is narrower: a decoder detail path that demonstrably preserves the intended edits of a fixed music-restoration model, under the registered fidelity, quality and target-attribute constraints. No result currently establishes that claim or A/A* readiness.

Evidence: `outputs/v16_20261108T162135Z/b2-memory-design/{intent,result}.json`, `vae-mode-check/result.json`, `b2-source-compatibility/result.json`; `scripts/v16/b2_memory_design.py`.
