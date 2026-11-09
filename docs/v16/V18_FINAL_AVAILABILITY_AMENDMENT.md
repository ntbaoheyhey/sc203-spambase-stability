# v18 final-validation availability amendment

The user explicitly approved: **Duyệt 3 UNAVAILABLE, tiếp tục** in response to
the exact proposal recorded in `V18_STATE_CHECK.md` and commit `49f9347d`.
This approval follows the read-only discovery of a third unresolved metric
intent created immediately before the historical STOP; it is not based on
whether the affected configuration wins or loses.

The original 150 sampled configurations and all slot states remain unchanged:
148 COMPLETE and 2 FAIL. Original failed slots 0 and 4 remain FAIL and their
final configurations remain UNAVAILABLE. Slot 37 remains COMPLETE for its
original inner-CV work, but its final-union configuration is also UNAVAILABLE
because one required metric request has an intent without a persisted result.
No score is imputed and none of the three requests may be repeated.

The additional exact request is pinned by
`outputs/v16_20261108T162135Z/v18/state-check.json`:

- slot 37; fold 1; trial 7; sample `1558414_deg2`; requested branch B1-0;
- config transfer `route`, alpha `0.7753897217546442`, time width 9,
  frequency width 1, clamp factor 10;
- config hash `dd9721f0fa9e076fcfd1be5aaf05df039130275c5349043ec63114ed4c520af8`;
- request ID `70fa527f09a62273083075360b3da598cefdfcf795143776f17db06d26e29a47`;
- intent hash `ec9caec30dccc0e6943051e8257d822ca353668184fe8116b866521f0755301d`.

Resume only the fixed final union from its 124 immutable indexes. A separately
committed entry point must check the original binding, journal, all five outer
results, all three exact missing requests, prior STOP receipt, source hashes,
and controller/study locks. It must prohibit trial advance and record zero new
allocations. Use the existing canonical Mac controller/model environments and
storage budget. There is one diagnosed continuation of this distinct user-STOP
interruption; no automatic retry is authorized.

For acceptance A2, preserve the original requirement and mark it superseded
only as to unavailable coverage: final union expected 147 EVALUATED +
3 disclosed UNAVAILABLE, with the unchanged 148 COMPLETE + 2 FAIL trial budget.
Every scientific threshold, objective, search space, seed, fold, route rule,
KL/PQ/lag amendment and tolerance remains unchanged. Neither C* test scoring
nor an early read of fixed-B1 test metrics is authorized by this amendment.
