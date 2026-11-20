# C4 implementation deviations and remedies

## DVT001 — Zimtohrli receipt getter, 2026-11-20
Private c4-zimtohrli-r1 built and installed source-pinned pyohrli0.2.1 successfully on Kaggle. Its distance call ran, then receipt construction raised AttributeError: the Python wrapper advertises legacy NSIM/full-scale getters absent from the pinned C++ method table. No completed result or metric admission exists. Preserve build.log, kernel.log, manifest and exact r1 source.

Remedy r2 removes only those unavailable metadata getters, records their unavailability and the unmodified default C++ constructor policy, and adds an equality check against the direct upstream default distance call. The upstream commit, Highway revision, numerical controls, input policy and tolerances stay fixed. No MOS mapping or invented parameter values. Primary source inspection: cpp/zimt/pyohrli.py and cpp/zimt/pyohrli.cc at bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94.

## DVT002 — pre-save rate limit, 2026-11-20
BSRNN smoke r1 was never saved: a full live-capacity status read returned429 at2026-11-20T02:50:15Z, with manifest PREPARED and save_may_have_occurred=false. Preserve admission-errors.jsonl and park admission during cooldown. Unknown save acceptance is never retried.

Keep one complete fully paginated account scan after input-access verification, immediately before quota/lease/save, instead of an additional redundant scan before input checks. Every listed status, QUEUED and all-lane residuals still count; limits2GPU/5CPU stay unchanged. Pace status reads and retry transient read-only failures at most three times with15/45-second backoff; any unreadable status still fails closed. New mocked pagination/backoff tests run only on Kaggle. Exact-ref reconciliation, immutable source/package checks, fresh quota and fresh lease guards remain.
