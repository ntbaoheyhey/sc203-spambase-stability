# Prospective validation retention design

Prepared before any official validation trial or selected test. This changes the
operational storage design in `WS5_PROSPECTIVE_SELECTION.md`, not a scientific
gate, search space, metric, fold, seed, trial budget, or selection rule. The
original document and the earlier all-floats capacity audit remain in history.
Official execution remains blocked by the original KL/PQ and Step0 checks.

## Scope and authority

The user requires every run and intermediate parameter to be recorded, prohibits
deleting SC203 research outputs to make space, and permits at most 150 validation
trials. The additional commitment to persist every trial's float waveform was an
implementation choice in the prospective WS5 document, not a requirement to
retain all 19,200 intermediate audio files in the user prompt. No real trial has
used that choice. This prospective redesign preserves all existing artifacts;
it creates no disposable waveform files and deletes no research output. The
fixed WS3 test experiment still retains its full pre-clamp float archives and
PCM16 exports as registered. No original scientific gate is amended here.

## Durable records for each validation render and score

- Full configuration, resolved variant, sample/source identity, original X/V/S/C
  hashes, common support and exact runtime/source/model pins.
- SHA256 of the exact float64 NumPy serialization before clamping, its byte size,
  dtype/shape, peak, and out-of-range count and fraction. These hashes are audit
  evidence, **not a claim that intermediate float bytes remain stored**.
- SHA256 and byte size of the exact PCM16 WAV serialization used for evaluation,
  plus the canonical clean-reference PCM identity. In-memory WAV serialization
  and decoding apply the same quantization as the retained file exporter.
- Complete per-sample metrics and all Audiobox axes, per-call intent, elapsed
  time and completion hash. Score caches bind audio/reference hashes, requested
  attributes, runtime and model provenance. Never synthesize missing scores.
- Every trial/fold/constraint/route/normalizer and failed or interrupted slot in
  the existing append-only journal. No change to 150 total allocations, the five
  seeds, source CV, fANOVA/PED-ANOVA or the freeze-before-test rule.

Only one sample and one variant are materialized at a time in memory. PQ uses
the released tensor entry point with float32 PCM16-decoded stereo averaged to
mono and the original 44.1 kHz rate. Before using this execution path, verify
exact agreement with the released file entry point on generated fixtures. This
is an internal implementation check; it cannot make external PQ parity pass.

A durable score is reused without rendering or model evaluation. A render
receipt without a score may be reconstructed from the pinned X/V/S and recipe;
every pre-clamp and PCM hash must match before the first metric call. An existing
metric intent without a durable score is ambiguous and blocks automatic retry.
There is no new configuration, replacement trial, or favorable missing value.

## Final selected artifact and limits

Before freezing a nontrivial winner, reconstruct its official-validation audio
and retain float64 archives and PCM16 files for every required resolved variant.
Require exact pre-clamp and PCM hashes against the winning trial receipts.
Reconstruction is not rescoring and does not change the selected parameters.
Any mismatch blocks freeze; it must not trigger a different candidate choice.
Keep source/runtime dependencies available because hashes alone cannot recover
discarded in-memory arrays. This is a reproducibility tradeoff relative to
retaining every candidate's raw float bytes, and is disclosed explicitly.

Allocate a conservative 16 GiB envelope for all validation metadata, trial
snapshots, optional retained winner audio and transaction slack. Check actual
allocation before each write; do not assume metadata sizes without measurement.
The fixed test remains bounded at 175.41 GiB, with 15 GiB system headroom. The
combined provisional envelope is 206.41 GiB, below the approximately 218 GiB free
snapshot. This is not an OS reservation or permission to overrun the disk.
The full envelope and per-write checks must be enforced by the eventual
controller before any real launch. If insufficient, retain all evidence and
stop that execution path without changing source coverage or study allocation.

Implementation and generated-signal verification are recorded separately.
No official trial, real B1 score, frozen selection or method result is created by
this design. The pending scientific amendment still requires its own explicit
answer; this storage change does not supply one.
