# Historical stop — superseded by amendment-2

The user explicitly continued at 2026-11-10 17:24Z and replaced the impossible expected-audio-hash-from-metadata wording. This stop is no longer active. Phase R continues without new audio; FGD uses HF revision tree/LFS provenance under AUTHORIZATION.md amendment-2. Historical evidence below is preserved.

# v21 evidence-backed stop

Updated 2026-11-10T17:20:11.768253+00:00. This is a user-listed stop condition, not F2 success.

The 16:25Z amendment requires selected FGD audio SHA256 to match expected values in the verified metadata. Exhaustive inspection verifies all 1,894 metadata files and scans all 175,000 rows (164,500 official train): zero hash/checksum/digest-named fields and zero 64-hex digest candidates. The receipt hashes bind metadata JSON, not FLAC/WAV bytes. The existing headerfix loader computes audio hashes after retrieval; those receipts do not meet an independently expected digest check. No corruption is alleged.

Evidence: `outputs/v16_20261108T162135Z/v21/audio-hash-contract/audit.json`; reproducible audit: `scripts/v21/audit_audio_hash_contract.py`. Stop authority: `docs/v20/AUTHORIZATION.md:47,88`. The full-local-audio waiver remains valid.

Phase R H1–H4/Holm branch: unresolved; complete-support analysis has not run. R0 versus R2 ViSQOL and final train/test codec ceilings: pending. F0.1 and F0.2: not run, not FAIL. G-F1 and F2: not reached. No fresh-test score or duplicate sealed request was made.

Four dev-1 CPU bundles remain prepared, committed and unsubmitted. All four recipients verified five private input metadata/listings; original versions/script/local receipt hashes match. API Viewer grants suffice for those reads without joining a group. Mounted-byte verification has not been exercised. See KAGGLE_SHARING.md and recipient-verification receipts.

Logged v20 T4-hours from eleven terminal receipts (estimates, not billed account use):

| Account | Logged T4-hours |
|---|---:|
| aajayagh | 4.537314861 |
| lquangnhtt | 4.177372492 |
| sirvesta128 | 0.000000000 |
| mnhcutephoomaique | 0.000000000 |
| vientaifjs | 0.000000000 |
| tietietie | 0.000000000 |

New v21 T4-hours: 0. No quota exhaustion is claimed. Source hashes: `outputs/v16_20261108T162135Z/v21/stop-closeout/receipt.json`.

Watcher stopped cleanly via STOP_WATCHER. The existing collector and original Kaggle jobs were not killed or resubmitted. Latest remote statuses remain timestamped/stale because the collector holds the account read lock; <=9-minute poll coverage was not achieved. Collection can continue under its existing parent loop; future receipt changes must be reconciled before another collector or job. External awake process replacement was observed, not performed. Other deviations: stale checkout recovery and corrected local inspection formatting; no scientific/runtime change.

Decision needed for continuation: supply an independently expected audio digest manifest tied to the pinned revision, or explicitly amend the requirement to an approved provenance scheme (for example verified shard identity plus metadata-row matching and post-extraction FLAC/WAV receipts). A shard digest is not automatically an approved substitute for per-audio metadata digests; do not silently weaken the check. Phase R remains scientifically gated and can be resumed explicitly as a separate scope if desired. No new authorization is inferred here.

Resume prompt: Read STATE → AUTHORIZATION → HANDOFF_v21 → PROGRESS tail; pull ff-only and reconcile HEAD/committed receipts. Honor the recorded hash-contract stop until explicit continuation resolves its scope. Preserve all prepared bundles, original submissions and active collector; do not resubmit. Only then continue Phase R and conditional FGD.
