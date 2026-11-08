# Official fixed-test controller: prepared, not scientifically executed

The public entry point `scripts/v16/b1_official_controller.py` now connects the
committed official metadata plan to bounded rendering, per-audio scoring and
complete campaign collection. The original Step0, scalar-parity and PQ-parity
checks still refuse execution before model imports, waveform reads, output
directories or GPU work. There is no option to override a failed gate, select a
favorable sample, relabel official data as generated data or change the cohort.
Successful official numerical execution remains **unverified**.

For a permitted run, the controller binds committed source and metadata hashes,
holds a single-writer lock, and uses exclusive intent/result receipts for each
attempt. It checks gate evidence, source hashes, STOP and the whole-run storage
envelope before every new sample. The default batch covers the complete 1,400
samples in fixed manifest order. A smaller batch limit only pauses that same
immutable campaign; it does not create a new experiment or select a subset for
reporting. Completed per-sample results are reused on resume. Ambiguous metric
invocations remain blocked rather than silently repeated.

The full collection requires 1,400 samples and 200 source identities. Its output
status is `SCORES_COMPLETE_ANALYSIS_PENDING`, not a success verdict. The final
analysis, seven-rule assessment and rendered report now have a prospective
provenance adapter, documented in `B1_OFFICIAL_ANALYSIS.md`. Its generated-fixture
checks pass; its successful official path remains unverified. No official B1
score or selected configuration exists.

## Scheduling correction and recovery evidence

The inherited controller called `advance(1)` repeatedly. Each invocation verified
all previously completed sample lineages. A 1,400-sample uninterrupted run would
therefore incur 979,300 redundant prior-sample visits, beyond required checks.
Ten common-support stereo PCM16 waveforms per visit correspond to about 47.06
TiB of extra PCM hashing. This is an analytical IO count, not measured disk
traffic or elapsed time; operating-system caching can affect physical reads.

The corrected controller calls `advance(maximum_samples)` once, with a capacity
and gate callback before each new sample and progress notification after its
durable result. Full-batch traversal is linear. Resuming still verifies earlier
durable records once, and full collection verifies the entire cohort. No hash
check, source, branch, metric or waveform-retention commitment was removed.

The inherited controller's 29 refusal/journal controls remain preserved with its
exact source in `official-controller-refusal-audit/controller_at_pass.py`. After
the scheduling change, **18/18 controls passed** using the two already-scored
generated identities. They verify interruption before execution, interruption
after durable publication, unchanged recovery results, one lineage visit per
sample in a full batch, callback order, and continued refusal of all three real
scientific failures. Scalar scores and embeddings are bit-identical to the
existing fixture. No model, metric or transformation was called again; no
official waveform payload was read. These are software checks, not B1 findings.

Evidence: `outputs/v16_20261108T162135Z/campaign-batching-audit/{intent,result,table_comparison,cli-refusal}.json`.
The original controller source and earlier campaign source are preserved under
`outputs/v16_20261108T162135Z/official-controller-refusal-audit/`.
