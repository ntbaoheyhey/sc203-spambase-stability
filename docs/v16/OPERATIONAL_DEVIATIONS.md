# Sai lệch vận hành v16

Verified: bàn giao semantic v15 cuối08:42Z, v16 nhận lúc16:19Z. Có khoảng trống>75phút giữa hai lượt; chat đang hỏi/đáp về reproduction rồi mới giao v16. Không nhận cadence liên tục cho khoảng lịch sử này. V16 đo cadence từ startup mới.

Home clone được prompt nêu không tồn tại; dùng worktree hiện hữu đúngbranch/repo/HEAD. Không di chuyển/xóa dữ liệu.

Correction at resume18:xxZ: home clone exists on orchestrator-sc203; prior statement that it did not exist was inaccurate. Correct active worktree remains research-v5-panel. No home-clone files changed.

2026-11-08T18:56Z: checkpoint f71e0f59 accidentally included eight receipt files containing absolute local script paths. A syntax error in the export check was followed by commit/push because the shell did not fail closed. No credential pattern was found, but this violates the no-absolute-path requirement. Raw receipts were immediately removed from the tracked tree while retaining their local bytes/hashes; portable exports and a mapping receipt replace them. Remote history is not rewritten. Subsequent shell mutation blocks use set -e; common.launch/artifact enforce relative workspace paths. A18 must retain this deviation rather than report a perfect historical PASS.

2026-11-08T20:28Z: inherited v16 auto-snapshots displayed the historical v8 summary (23.693540 T4-h) under a generic ledger label. Launch gates and semantic handoffs already used all three append-only ledgers (35.495520382 encumbered T4-h); no launch used this display. The snapshot now reads those ledgers, labels provisional/reserved hours, and includes the existing v16 reminder in the process inventory. Historical snapshots remain. The first display-verification assertion used a mis-transcribed expected total and its FAIL is retained; independent Decimal summation verifies the corrected display. No controller was killed or duplicated.

2026-11-08T22:55:39.389208+00:00: Interim cadence audit found68min43s between committed semantic handoffs11b652c(16:22Z) and5a611aa5(17:30:43Z), exceeding60min. A17 cannot be a fullPASS. The17:12resume JSON records active work but is not proof of a committed semantic handoff. No within-v16 committed gap exceeds75min, and no idle period is inferred. Evidence: requirement-evidence-audit/handoff-cadence.json.

2026-11-09T00:36:18.509545+00:00: Selected-adapter unittest invocation was observed before its verification receipt was recorded. The receipt is explicitly labelled post-execution ingestion; no prospective timestamp is invented. Fourteen software tests passed on invented metadata/generated signals, with no official scoring or new trials. Future launches retain the existing intent-first rule.
