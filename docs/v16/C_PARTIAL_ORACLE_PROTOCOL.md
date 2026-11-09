# Prospective partial EQ oracle on official validation

Purpose: measure how much fidelity known reversible EQ can recover while the B1
core runs. This is a target-informed operator diagnostic, not a deployable method,
trained model, selected B1 configuration, test result or A/A* contribution claim.

Cohort: all21 OPERATOR_CHECKED entries in the committed operator-provenance-val
records, drawn from the original64 official-val examples. All other43 entries
remain listed with their earlier operator/metadata limitations. Eligibility uses
the fixed, previously audited stable shelf/xband inverse, never oracle scores.
No official-test audio or metric enters this pilot. No parameter is searched.

Transform: apply each recorded stable inverse SOS cascade to the observed stereo
input in float64, with zero filter initial state. Use the true recorded EQ
parameters. Do not fit gain, delay, DC, an IR, routing, or any coefficient to clean
audio; do not insert a normalization factor absent from metadata. Process the
common1320960-frame prefix at44.1kHz. Preserve the exact float output losslessly,
then clamp to[-1,1] and export PCM16 for every scored branch. Report pre-clamp
peak/out-of-range fraction. Original input and source audio remain unchanged.

Branches: copy-input X, SonicMaster S, and this single partial oracle O, evaluated
against the same clean prefix. The canonical Torch-first CPU environment,2threads,
unchanged upstream KL/mel-SSIM/target-attribute functions, released Audiobox PQ
preprocessing and existing paired_metrics MR-STFT/LSD formulas are used. Reuse
original validation X/S scalar/PQ receipts only after matching PCM, clean, attribute,
runtime and receipt hashes. Missing baselines are scored once in this separate
pilot. One baseline repeat checks the new entry point before O scoring; it is
recorded as a control, never a new selection trial. No CLAP/FAD is computed for
this small, narrow cohort. Old external KL/PQ discrepancies remain disclosed.

Report all21 and every observed EQ label, plus both pre-existing forward-generator
normalization flags (9 without/12 with the unrecorded normalization branch). That
flag is descriptive, never used to change the inverse or omit samples. Show X/S/O
means and paired O−S differences with source-bootstrap95% intervals (10,000 draws,
seed20261109). Singleton groups have no inferential CI. Intervals are pointwise
exploratory; no multiple-testing-adjusted win or locked B1 criterion is claimed.
Report target-attribute errors and clipping diagnostics as well as fidelity/PQ.

Resources: no new GPU use,2CPUthreads, at most1GiB additional retained files.
Before launch reserve that1GiB plus2MiB over the existing whole-study requirement;
retain its original category limits and15GiB headroom. Recheck before each sample.
The pilot uses a separate mutex/cache; never write into the active B1 campaigns.
Keep intents/results, input/output/source hashes and every failure; an ambiguous
metric intent is not replayed automatically. Stop on root STOP or a hash mismatch.

Full-level inversion remains incomplete: random normalization, removed DC,
quantization and possible clipping are not recoverable from these parameters
alone. A promising partial result would motivate later work on operator/level
uncertainty; it cannot establish a general restoration gain or change B1 selection.
