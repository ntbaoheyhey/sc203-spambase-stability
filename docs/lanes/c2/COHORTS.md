# Method B cohort lock

Metadata membership locked at 2026-11-20T02:42:08.371733+00:00 by the selection rule committed at 935ba5d808086ddfcf4d35f317bc229825f24f9e. No waveform, scientific outcome or VERDICT body was opened. C1 identity refresh was pinned at dc6e472fef8e08e76f9b0d0ca3396d489d0aafa2; 4,374 historical/protected source IDs were excluded. The audit checked all 384 selected metadata rows against their original shard and row hashes (352 distinct shards).

| Artifact | Sources | SHA256 |
|---|---:|---|
| outputs/lanes/c2/cohorts/dev.json | 144 | 07ba678bb4f1862f7680aa334434130872237a174ac856dc5c762d92726091cd |
| outputs/lanes/c2/cohorts/confirm.json | 240 | 34ab91413a3667f1ae5a620c95ef93f3503b1bb49640e20a0084c59c3ceef4a1 |
| outputs/lanes/c2/cohorts/lock.json | provenance | de3a5b909b4d689e7a464746a2171fb0b94a71ac697c33c5a8ada256fcb378e3 |

Each source supplies one variant of one of mic/real/clip. Each type contributes 32 dev-fit, 16 dev-select and 80 confirm sources. Pilot is the predefined eight dev-select sources per type (24 total). All are inner TRAIN with the upstream vocal label, a 30-second paired 44.1-kHz window and no declared hidden clipping. Dev-fit, dev-select and confirm share no source. The source is the sampling unit; stems, channels and time windows are not extra observations.

The dataset revision is 04cc0dd51ff748b41373308d9ee152796c840233. The metadata receipt hash is c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc. Exact type/variant/rank allocation and the historical identity pins are in lock.json. Verification is outputs/lanes/c2/cohort_lock_verification.json. Do not overwrite the lock or substitute rows after outcome inspection.

This is SC203-development-held-out confirmation. Released-checkpoint training exposure is UNKNOWN and artist/album independence is UNPROVED. The upstream vocal label is not a human annotation or an isolated vocal target. C1 acknowledged this scope in C2-012 on 2026-11-20T02:41:43.338468+00:00. Do not claim checkpoint-unseen music.

Waveform content hashes remain PENDING_KAGGLE_STAGING. A separate, immutable Kaggle staging receipt must bind these exact identities, the upstream dataset revision, decoded shape/sample rate and input/target bytes before scientific admission. Staging cannot change membership, read confirm scores or open official test. Large audio and weights remain remote.

C4 receives these paths, hashes and the pushed lock commit immediately. C4 owns every comparator and the common harness. C4 baseline FREEZE and C2 method FREEZE precede the one common confirm evaluation; no method quality results accompany the cohort handoff.
