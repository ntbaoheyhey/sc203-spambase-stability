# In-memory validation scoring — generated fixtures verified

Verified 2026-11-08 22:18Z: **25/25 controls pass**. The new execution adapter
`scripts/v16/b1_memory_selection.py` scored the existing two generated stereo
signals with the unchanged upstream scalar/attribute functions and released
Audiobox predictor. No official audio, real validation trial, inference GPU,
method decision or frozen test was used.

The two configurations were the existing identity (alpha 0) and alpha 0.5,
time width 3, frequency width 5, clamp 10. Eight distinct waveform/reference
pairs were evaluated. Every scalar, attribute and PQ value equals the earlier
file-backed fixture result exactly, as do all PCM16 WAV serialization hashes.
A separate released file-API PQ call on one retained candidate also matches.
This validates the in-memory PCM quantization and tensor input path on these
fixtures; it does not resolve the external KL/PQ parity failures.

The trial path wrote **zero WAV/NPY/gzip audio files**. Its immutable metadata
occupied 29,030 logical bytes for this small fixture and injected failure
records; the largest file was 5,652 bytes. This is a measured fixture size,
not a music runtime or full-study allocation guarantee. Full pre-clamp floats
and WAV bytes exist only while a sample is evaluated; durable records retain
their exact hashes, shape/dtype/size, peak and out-of-range counts, inputs,
recipe, runtime, metric intents, every score and completion hashes.

One candidate was subsequently reconstructed and retained as a float64 gzip
archive and PCM16 WAV. Both hashes match the trial's earlier in-memory values.
No metric was called during that retention step. This is an artifact export
control, not a selected method or a freeze. `WS5_STREAMING_RETENTION.md` explains
the prospective retention change and its reproducibility tradeoff. All previous
research outputs and the full-float WS3 test retention are preserved.

Reopening the execution reused all completed scores with **zero transforms or
model calls**. A durable score missing only its completion receipt was recovered
without evaluation. A declared metric call without a saved result refuses
automatic retry. Controls also reject score/float-receipt/input corruption,
thread changes, a second writer, and official-data scope before creating its
directory. A reconstruction hash mismatch prevents artifact creation.

The original generated fixture and both previous file-based score bundles are
retained. Actual execution used the unchanged v14 CPU model environment; no
dependencies were installed. The prospective real controller still needs to
enforce the whole-study storage envelope and connect official inventory/gates
and the source-CV runner. The adapter is not a security boundary for a caller
mislabeling real data as synthetic.

Evidence: `outputs/v16_20261108T162135Z/b1-memory-selection-controls/` contains
intent/result, runtime and model pins, both score bundles, execution lineage
and the retained-artifact receipt. The result records eight new scalar/PQ
calls plus one independent file PQ check, 6.409 seconds total fixture process
time, zero official trials and zero new GPU hours. No performance or scientific
claim follows from those generated signals.
