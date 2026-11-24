# Three fixed residual-mode extractors

This is an independent TRAIN harness extension. C2's N disposition forbids C2-dependent dev/confirm and does not grant scientific admission to this extension.

Bind the 15 runtime/source/config/license files from C1's committed TRAIN package v29-train-htdemucs-r2, with each original SHA in separator_sources.json. The same package already contains all three fixed adapters: htdemucs, scnet_small and melband_kj. Bind model/wheel assets and mount versions in separator_pins.json. Never load C1 test60 outputs.

Keep native vocal tensors and the exact C1 seed20261118, FP32, no TF32, no test-time augmentation, no shifts, no clamp. HTDemucs normalization/overlap.25, SCNet normalization/segment20/overlap.5, and Mel chunk352800/step176400 remain as pinned. C4 changes only the returned accompaniment to input mixture minus that unchanged vocal for all models. Its reconstruction is an algebraic identity and cannot validate separation quality.

Smoke uses clean C and damaged X for fixed TRAIN1430325/1622914, prefix1320960 of the full1323000 stereo44.1kHz waveforms. One visible T4, three models run sequentially; no metric, dev selection, inference repair or model choice. Preserve finite/native-vocal equality, float export and paired support. Prewritten residual reconstruction error tolerance is1e-6; a failed control is not a separator-quality verdict. This smoke does not yet establish parity against previously saved vocal waveforms or validate the vocal scorer.

Runtime setup reuses byte-pinned C1 wheels, model assets and source files. All installs, waveform reads and inference stay on Kaggle. Mac receives the small result/lock receipts only; source/stem hashes point to private remote artifacts. Record setup/load/inference times and allocated/reserved memory separately. Full reservation GPU-hours remain unknown unless measured independently.
