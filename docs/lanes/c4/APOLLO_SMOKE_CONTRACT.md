# Apollo smoke contract, before output

Source and weights: src/lanes/c4/baselines/apollo_pins.json. Preserve upstream source files byte-for-byte. Both source and weights use CC-BY-SA-4.0; retain attribution and license when distributing derivatives.

First candidate is the full-file author default in inference.py at e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6: BaseModel.from_pretrain(sr=44100, win=20, feature_dim=256, layer=6), eval and inference_mode, no chunking, no autocast, no gain fitting, FLOAT WAV export. This candidate consumes one of the maximum three published configurations. Do not introduce chunking or lower precision after examining quality. An OOM is a failed feasibility attempt, retained with its receipt.

Smoke inputs are the same two fixed TRAIN X files used for scalar parity, bound by parity_source_0.json and parity_source_1.json. No dev or confirm inputs and no quality metrics. Run one visible T4; report synchronized elapsed time and allocated/reserved peaks. Kaggle's full GPU reservation can differ from used devices, so account quota delta is not attributed job GPU-hours.

Acceptance: exact pinned checkpoint SHA, strict author state_dict loading, two finite stereo outputs with unchanged sample rate/support, and exact FLOAT export readback. This validates execution only; published-benchmark reproduction and applicability to SC203 degradations remain separate pending evidence.

All numerical/model execution and audio reads occur on Kaggle. The Mac collects result.json only. Models and waveforms remain in the private remote kernel.
