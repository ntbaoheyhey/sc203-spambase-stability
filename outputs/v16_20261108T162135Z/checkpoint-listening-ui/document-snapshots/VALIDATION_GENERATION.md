# Official validation generation

Verified 64 official-val sources, one stratified variant each, 256 PCM16 WAV hashes. No overlap with run1400 sources. The existing private lquangnhtt T4 run completed; no relaunch.

Euler 10 steps, guidance 1, seed 0, float32, VAE mode, pinned code/checkpoint revisions are recorded in the run lock. One T4-hour reservation remains conservative until reconciled. No selection or new method scoring has occurred; G-R and Step0 still apply.

Evidence: `outputs/v16_20261108T162135Z/val64-verification/result.json`, `verified_files.json`, `run_lock.json`.

Coverage audit at19:21Z: all64 generated samples are single degradations:32EQ and32Dynamics. They cover12specific labels, with some labels having only1–4sources. This is not balanced coverage of all19tasks or mixed degradations. Any later router must retain SonicMaster on unsupported types unless additional official-val evidence is obtained; no test source can fill this selection gap. Complete pinned metadata is in `val64-parameters-headerfix/result.json`; parameters were read without new audio/inference. The1T4-hour reservation remains fully charged; no budget credit or additional launch has been taken.
