# v18 fixed-B1 S2 diagnosis and single rerun boundary

Classification: **provenance-check bug, not a statistics or measurement failure**.
The retained original attempt 0000 failed with
`Metric invocation association or completion differs`, at the exact-file-pin
comparison inside `verify_collection`, before numerical analysis imports or group
statistics. The original error/traceback alone was exposed first, after the locks.

## Ordering before access

Selection report: 253194dd. C* preregistration: f29c9ba9.
Selected validation retention: 40b0c3c2. C* freeze: 29e881eb.
First instrumented v18 S2 error access: 2026-11-09T23:22:00.996834Z.
The access intent verifies the committed files and ancestor order before opening
the failed receipt. This and the prior agent attestation document the access
order; they are not an OS-wide file-access audit. No C* test score exists.

## Reproduced cause

`StreamingScores.cached` keys an invocation by kind, audio SHA256, clean SHA256,
attributes and runtime SHA256; filesystem paths are deliberately not cache keys.
VAE files `1825567_deg3_vae.wav` and `1825567_deg4_vae.wav` have identical bytes:
SHA256 `ea9c21711363b98f0bdfdedda328027dae87d2433baf1ff08c6e7dc95652fb80`.
For sample 1825567_deg4, the scalar, supplementary and embedding invocations
therefore reuse the earlier completed deg3 receipt. Their canonical request paths,
requests and completion seals match exactly. Both physical files verify against
the same hash. The clean reference is unchanged (or absent for embedding).

The old checker additionally demanded exact equality of the path-plus-hash audio
pin. This wrongly rejects the scorer's valid content-addressed reuse. A full
metadata scan of 1,400 samples / 39,200 invocation references finds exactly these
three strict-path mismatches, all on VAE; no other request or seal mismatch.
No metric values were exposed by this diagnostic, recalculated or changed.

## Bounded repair and controls

Only `b1_collected_evidence.py` changes: require matching content SHA256 and verify
both the recorded and expected physical files through the original EvidenceReader.
Reference presence must still match exactly. Keep the exact request, canonical
cache path, completion seal, original sample/source/branch association, runtime,
render hashes, finite-value and flattened-table checks unchanged. No path alias
can bypass a file-hash, portability, symlink or conflicting-pin refusal.

Seven generated-content tests PASS: original path-inequality reproduction with
both hashes checked; exact pin accepted; distinct bytes rejected; either file's
tampered bytes rejected; reference presence enforced; path traversal rejected.
The all-sample metadata audit also passes. No evaluator, renderer or model was
called. The statistical sources, thresholds, groups, resamples, Holm family,
seven criteria, KL/PQ/lag amendment and 1e-6 scientific tolerances have an empty
diff against the starting v18 HEAD.

Commit this diagnosis, repair and controls before launching the one S2 rerun via
the unchanged committed `scripts/v16/b1_official_analysis.py`, canonical
`.qa/v14-device/bin/python`, under `nohup caffeinate -dimsu`, using the exclusive
`execute_once.py s2` receipt boundary. The watcher remains unable to auto-launch.
If that second analysis attempt fails, stop S2 and report; do not retry again.

Evidence: `v18/s2-diagnosis/access-intent.json`, `original-error.json`,
`provenance-controls.json`, and the unchanged original attempt 0000 under the v16
output root. The full audit pins the fixed table and repaired check source.

## Observed second failure — stop, no third attempt

The single rerun started at 2026-11-09T23:27:04Z after repair commit 3401e4a7
was pushed. Its wrapper exited with code 3 at 23:27:05Z:
`Immutable controller document differs`. The retained analysis binding pins the
old b1_collected_evidence.py hash; the new intent pins the committed repaired hash.
That is the only binding difference. Source pins, controller binding and statistical
parameters were compared without opening test metric values.

The immutable binding write precedes collection verification, numerical imports
and the inner try/finally. Consequently attempt 0001 has an intent but no inner
result receipt; the outer execution wrapper durably records FAIL. No analysis,
decision, group cache, statistical runtime or report was generated. Preserve all
original files; do not overwrite the binding or fabricate an inner result.

The alias audit verified all request references but missed the existing binding's
incompatibility with a changed checker hash. This was an avoidable preflight
omission, not a statistical or scientific failure. The one permitted rerun is now
exhausted. v18 explicitly requires stopping S2 after a second failure, irrespective
of whether the new cause is understood. No third attempt was launched or authorized.
All seven fixed-B1 criteria, CIs, Holm results and comparator verdicts remain NA.
See `v18/s2-second-failure.json` and `v18/s2-execution/` under the output root.
