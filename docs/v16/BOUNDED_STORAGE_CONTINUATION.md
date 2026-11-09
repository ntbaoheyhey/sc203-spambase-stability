# Bounded storage continuation after the 05:10Z stop

The fixed and validation controllers stopped at 2026-11-09 05:10Z because
their conservative reservation for every remaining incompressible output no
longer fit. The disk itself still had 129,210,159,104 free bytes at the reviewed
05:15Z preflight. No audio evaluation failure caused this stop.

Verified preflight: 559/1,400 fixed sample completions; 51 validation slots
allocated (48 COMPLETE, two original FAIL, one pending slot50 in fold1).
There are 5,921 completed validation metric receipts and no new unresolved
metric invocation. The two historical ambiguous intents remain untouched.
Original fixed and validation bindings are identical to their launch versions.

The continuation reserves an 8 GiB window for imminent fixed-test growth,
the entire remaining 16 GiB validation allowance, and at least 15 GiB free
headroom. Both original cumulative category ceilings remain enforced.
The fixed controller checks actual allocation before each sample; its renderer
also checks free space before every audio/archive write. Validation retains
its existing per-write charges and actual allocation audits. The full next
fixed sample, including all branches and reference exports, is bounded below
160 MiB; the 8 GiB window exceeds 32 such sample bounds.

This is a change to resource scheduling, not the scientific protocol. It no
longer guarantees room for the entire remaining campaign before the next sample
starts. If real space becomes insufficient, the same guards stop before the
next output. It assumes no future compression, deletes no output, changes no
metric, and spends no new GPU quota. External writers can still consume space;
these are cooperative checks, not an operating-system reservation.

Eight resource controls passed: sample bound, finite window, retained headroom
and validation allowance, exact shortage boundary, total category limits,
imminent validation charges, external growth, and invalid/weakened reserves.
Evidence: `outputs/v16_20261108T162135Z/rolling-storage-preflight-v2/`.

Resume the original campaigns once through `resume_campaign_rolling.py`.
The fixed path requires the unchanged preflight snapshot. The validation path
requires the unchanged journal and historical ambiguous intents, resumes slot50,
and permits at most 99 new slots: total150, 30 per fold, original sampler.
Completed renders and scores are reused through their existing hash checks.
Commit this document and the reviewed adapters before launch. Retain both
05:10Z FAIL receipts; do not reinterpret them as successful runs.

The initial preflight is retained. The v2 preflight rechecks the same eight
controls after a trailing blank line was removed for the Git whitespace check;
no executable statement changed.

V2 completed all checks, then its registry append refused a duplicate ID.
The original entry was preserved. A separately labelled post-execution receipt
in `rolling-preflight-registration-recovery/` registers the exact v2 evidence
and verifies its source pins; no numerical operation was repeated.
