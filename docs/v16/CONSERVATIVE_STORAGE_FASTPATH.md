# Conservative storage check before validation continuation

The read-only profile of the inherited validation controller showed directory
traversal and file-stat work while its model worker waited. Repeated complete
storage proofs took 2.28–2.81 seconds each at 186 completed fixed samples.

The prospective adapter reuses only already verified, immutable completed-branch
reservations. Let U be their original byte bounds, A their actual bytes, and F
all fixed output bytes. The existing required-free calculation subtracts
F + (U − A). The fast check subtracts U only. Because F ≥ A, the fast check
reserves at least as much free space. It never credits incomplete branches or
future compression. It verifies every credited file's identity/signature on
each call and falls back to the unchanged full proof if space is tight.

The original 150 trial slots, source CV, numerical code, fixed/validation storage
caps and 15 GiB headroom are unchanged. The fixed controller continues enforcing
its own category; validation write charges remain untouched. No output is deleted.

Thirteen controls passed, including 1,000 randomized valid envelopes, exact
boundary behavior, changed-artifact refusal, unchanged validation reservations
and the full-audit fallback. A read-only real-data check verified 1,116 completed
branches and 5,022 signatures. Fast checks took 0.097–0.102 seconds and reserved
1,324,709,824 more bytes than the full calculation; available space covered both.
These are storage timings, not model-throughput or scientific improvements.

The continuation's seven-case preflight function is AST-identical to the tested
version at 539d8d33. Only the pinned storage class changes. The 11-case invocation
allocation guard remains unchanged. The original slot8 completed successfully;
the historical wrapper then failed its expected eight-slot assertion. The study
has nine slots: seven COMPLETE, two original FAIL, none pending. The continuation
may allocate at most141 further slots, without reset or replacement.

Evidence under the v16 output directory: conservative-release-budget-controls/,
conservative-release-runtime-audit/, validation-pending-resume/result.json and
b1-official-validation/attempts/0004/result.json. Raw stack sampling is retained
locally only. No official metric was recomputed for this audit.
