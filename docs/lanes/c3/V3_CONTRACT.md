# Independent waveform check

The eight IDs were committed at062c869eeec1ff735ac2a4825963746811ffc396 before score inspection. No replacement or outcome selection.
First execution covers S_on and S_off, raw whole0:1320960 and tail882000:1320960 at44100Hz. It excludes aligned scoring and other metrics.
Hash every original clean/candidate FLOAT WAV on Kaggle before scoring. Mount the two pinned private inference outputs and two staging outputs; no waveform or model download to the Mac.

Audiobox Aesthetics0.0.4 is installed independently from its hash-pinned PyPI wheel, using the official tensor API, original checkpoint SHAa4931a7a01c3e6733352e9d85371835f03bf9135f8b31e1583c23538811d4a32, CPU float32 and no autocast. Library-native10s windows/weights are retained.
ViSQOL is built independently from source commitc3aa2e498e0f7f14202643594335a0b9ee40bdd9 with Bazel5.1.0 and the original audio SVR model SHA1e8246ed33bf36dc5c859351f7110f2cd31f98661989715c0fcf974ec48d3e2e. Use48kHz mono PCM16; whole score is mean of three equal crops; tail is scored directly.
The initial independently written transport uses float64 channel mean followed by scipy.signal.resample_poly160/147 with defaults, before PCM16 serialization. Any comparison with the pinned C1 transport happens only after this independent source is committed/pushed; changes must be documented and distinguish implementation diagnosis from independent evidence.
Keep the existing1e-9 relative point tolerance unchanged. Any discrepancy requires a third minimal Kaggle calculation before FINDING. Installation failure is infrastructure failure, not a scientific result.

Original sources opened: https://github.com/facebookresearch/audiobox-aesthetics ; https://pypi.org/project/audiobox-aesthetics/0.0.4/ ; https://github.com/google/visqol ; pinned ViSQOL WORKSPACE. The0.0.4 wheel was read without executing it on the Mac. No C1 metric/scorer implementation has been read for this source at creation.

After independent source0f5c7bdbcd was pushed, inspected the pinned C1 transport and paired worker. The declared resampling contract is soxr_hq, not the initial generic polyphase assumption. r1 was never submitted and is superseded with all source bytes retained. r2 uses float64 mono/soxr_hq/explicit clipping before PCM16 and the official Audiobox FLOAT-file API, preserving its downmix-before-resample order. This is disclosed transport parity after the initial independent implementation; metric installation/build remain independent, with no C1 module imported. Tolerances, sample, arms, support and target values are unchanged.
