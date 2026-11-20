# C4 implementation deviations and remedies

## DVT001 — Zimtohrli receipt getter, 2026-11-20
Private c4-zimtohrli-r1 built and installed source-pinned pyohrli0.2.1 successfully on Kaggle. Its distance call ran, then receipt construction raised AttributeError: the Python wrapper advertises legacy NSIM/full-scale getters absent from the pinned C++ method table. No completed result or metric admission exists. Preserve build.log, kernel.log, manifest and exact r1 source.

Remedy r2 removes only those unavailable metadata getters, records their unavailability and the unmodified default C++ constructor policy, and adds an equality check against the direct upstream default distance call. The upstream commit, Highway revision, numerical controls, input policy and tolerances stay fixed. No MOS mapping or invented parameter values. Primary source inspection: cpp/zimt/pyohrli.py and cpp/zimt/pyohrli.cc at bca3c9cdaa505b2c1c2c4ef083c514db9f5f1d94.

## DVT002 — pre-save rate limit, 2026-11-20
BSRNN smoke r1 was never saved: a full live-capacity status read returned429 at2026-11-20T02:50:15Z, with manifest PREPARED and save_may_have_occurred=false. Preserve admission-errors.jsonl and park admission during cooldown. Unknown save acceptance is never retried.

Keep one complete fully paginated account scan after input-access verification, immediately before quota/lease/save, instead of an additional redundant scan before input checks. Every listed status, QUEUED and all-lane residuals still count; limits2GPU/5CPU stay unchanged. Pace status reads and retry transient read-only failures at most three times with15/45-second backoff; any unreadable status still fails closed. New mocked pagination/backoff tests run only on Kaggle. Exact-ref reconciliation, immutable source/package checks, fresh quota and fresh lease guards remain.

## DVT003 — Apollo full-file T4 OOM, 2026-11-20
Private c4-apollo-smoke-r1 failed on its first fixed TRAIN input while using the unchanged full-file author default in FP32 on one visible T4. The log reports a3.66GiB allocation request with2.89GiB free; no quality score or completed result was emitted. Preserve exact r1 package and kernel.log.

Candidate2 uses the exact pinned README example6s/overlap1s/context1s/batch2, prospectively recorded in APOLLO_SMOKE_CONTRACT.md and apollo_pins.json. This consumes the second published configuration and changes inference context; it is not a path-only repair. No lower precision, allocator tuning or outcome-based configuration search.

## DVT004 — incidental K0 identity metadata
While inspecting C1 k0-stage-aajayagh-r1/result.json for runtime model hashes, its four historical official-test item identity/prompt/hash records were also printed. No score, test60 result, audio or model output was opened or used. Retain only the runtime asset pins for C4; existing fixed TRAIN fixtures/cohort and budgets remain unchanged. Future runtime intake selects assets metadata without displaying item records.

## DVT005 — CLAP receipt serialization, 2026-11-20
Private c4-msr-clap-r1 reached receipt serialization after writing embeddings.json, then failed because the finite-cohort control held a NumPy boolean. No PASS/result receipt exists. Keep embeddings, logs and manifest. R2 converts this single control to builtin bool and verifies all control types before serialization; model/revision, crop seeds, original-function parity, support, FAD computation and tolerances are unchanged. No quality-based change or published-challenge claim.

## DVT006 — separator/restorer import collision, 2026-11-20
Private c4-sep-bsr-smoke-r1 stopped at `from models.MelRNN import MelRNN`, before input processing or restoration, with ModuleNotFoundError. The separator bundle materializes a regular top-level models package, which shadows MSRKit's namespace-directory models. Preserve its package, manifest and kernel.log.

R2 loads the unchanged hash-pinned MSRKit MelRNN.py by explicit file path into a unique module name and checks that its two MSR dependencies resolve inside the pinned vendor directory. Weights, inference configuration, seed, residual policy, input waveforms and controls are unchanged. This is a path/import repair, not a new author configuration or quality-based choice.

## DVT007 — Demucs segment metadata serialization, 2026-11-20
Private c4-sep-bsr-smoke-r2 completed both input loops and wrote the remote audio files, then JSON serialization failed on Demucs' Fraction-valued segment metadata. No complete result/PASS receipt exists. Preserve r2 package, kernel log, runtime lock and all remote outputs; do not label the job verified.

R3 serializes the exact segment numerator/denominator plus its seconds value. This changes receipt representation only; all inference source/weights/settings, input order, residual identity and finite/export controls remain unchanged. No configuration search or score-dependent selection. Wall/VRAM evidence must come from a complete new receipt, not be invented from the failed job.

## DVT008 — public archive directory mismatch, 2026-11-20
Private c4-msrbench-intake-r1 failed at the unexpected-FLAC-parent check after the pinned archive size/SHA assertions. The card documents mixture/targets directories, but the full ZIP layout was not captured before this failure. No waveform decoding, model or metric call occurred. Preserve r1 source, manifest, private archive and kernel.log.

A separate inventory-only diagnostic mounts that exact private output, rechecks the archive digest, and records the ZIP directory without extraction or decoding. It admits no cohort or inference. Repair the parser only from its metadata evidence; keep the frozen archive and all250 DT0/target selection unchanged. This is an input-layout diagnosis, not a score-driven retry.

The first layout diagnostic save was explicitly SUBMISSION_REJECTED because the failed intake kernel is not an acceptable input source; preserve its rejection manifest and exact ref, never retry that save. Layout r2 instead downloads the same frozen archive on Kaggle and records only its ZIP directory. No local archive transfer, decoding, changed selection or scientific admission is introduced.
