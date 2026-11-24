# Apollo smoke contract, before output

Source and weights: src/lanes/c4/baselines/apollo_pins.json. Preserve upstream source files byte-for-byte. Both source and weights use CC-BY-SA-4.0; retain attribution and license when distributing derivatives.

First candidate is the full-file author default in inference.py at e84bcacc59d5455f05d86a5c97dd4aeb3c14dbb6: BaseModel.from_pretrain(sr=44100, win=20, feature_dim=256, layer=6), eval and inference_mode, no chunking, no autocast, no gain fitting, FLOAT WAV export. This candidate consumes one of the maximum three published configurations. Do not introduce chunking or lower precision after examining quality. An OOM is a failed feasibility attempt, retained with its receipt.

Smoke inputs are the same two fixed TRAIN X files used for scalar parity, bound by parity_source_0.json and parity_source_1.json. No dev or confirm inputs and no quality metrics. Run one visible T4; report synchronized elapsed time and allocated/reserved peaks. Kaggle's full GPU reservation can differ from used devices, so account quota delta is not attributed job GPU-hours.

Acceptance: exact pinned checkpoint SHA, strict author state_dict loading, two finite stereo outputs with unchanged sample rate/support, and exact FLOAT export readback. This validates execution only; published-benchmark reproduction and applicability to SC203 degradations remain separate pending evidence.

All numerical/model execution and audio reads occur on Kaggle. The Mac collects result.json only. Models and waveforms remain in the private remote kernel.

## Second published configuration, before its output

The full-file r1 candidate failed on its first TRAIN input with CUDA OOM; no output metric or quality selection exists. Retain r1 and its error log. The author's pinned README Evaluation example explicitly supplies chunk6s, overlap1s, context padding1s and chunk batch2. Register that exact example as candidate2 of the maximum3 configurations, with unchanged model/source/checkpoint/FP32 and the same two TRAIN inputs. README SHA2562d84169543dbfccbee5c563f18097635256ede59620c3e1b061a0128676bdc99 is added to the source pin before r2 packaging.

This is an author-published alternative with changed context, not an inference-identical runtime repair or a reproduction of full-file output. The default's OOM remains a feasibility result. Do not tune chunks, padding, precision or allocator settings against quality or silently replace the default in reporting. No listening.
