# Paper B evaluation contract — pre-parity v0
Not production-ready; C3 independent audit and C1 merge required.
## Shared semantics
Match C1 decision worker exactly first: waveform byte pins, 44.1kHz stereo support1320960, raw/aligned separated, no gain fitting, ViSQOL whole as three equal disjoint crops, PQ candidate and reference separately, KL native units/direction. Do not substitute a similarly named metric.
Vocal track: fixed separator/checkpoint for both candidate and clean reference; pin both outputs. Label pseudo-reference and report separator-only control. Never tune separator by method results.
FAD is a cohort distribution statistic, not a per-clip score; no FAD gate from 1–2 smoke files.
## Parity (written before C4 metric output)
Use first two TRAIN H1 part00 sources selected by existing order, all available arms; same source files and evaluator environment. Absolute tolerances: PQ 1e-5, ViSQOL 1e-5, Mel-SSIM 1e-6, KL 1e-7; relative tolerance 1e-6 additionally. Nonfinite or missing values fail rather than pass. Lag/support/IDs/hashes/units must match exactly. FAD parity needs the existing full embedding cohort; do not infer from scalar parity.
These are technical tolerances, not scientific margins. Before any scientific gate requires max technical error <= smallest relevant margin/1000, check it explicitly; margins remain C2 prereg authority.
## Extension registry (fail closed until pinned and verified)
Multi-Mel-SNR: exact official MSR implementation and configuration; no homemade replacement.
Zimtohrli: exact official MSR wrapper/package with preprocessing/scale recorded; distinguish raw distance from mapped score.
FAD-CLAP: fixed embedding model/checkpoint, window/padding/resampling and covariance implementation; record sample count.
Each metric must have code/version, preprocessing, weight hashes (or weightless), limitations, self/controlled-perturbation remote tests and runtime environment receipt. Missing optional extension yields explicit NOT_VALIDATED, never a fabricated value.
