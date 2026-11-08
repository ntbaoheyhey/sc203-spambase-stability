# Sai lệch vận hành v16

Verified: bàn giao semantic v15 cuối08:42Z, v16 nhận lúc16:19Z. Có khoảng trống>75phút giữa hai lượt; chat đang hỏi/đáp về reproduction rồi mới giao v16. Không nhận cadence liên tục cho khoảng lịch sử này. V16 đo cadence từ startup mới.

Home clone được prompt nêu không tồn tại; dùng worktree hiện hữu đúngbranch/repo/HEAD. Không di chuyển/xóa dữ liệu.

Correction at resume18:xxZ: home clone exists on orchestrator-sc203; prior statement that it did not exist was inaccurate. Correct active worktree remains research-v5-panel. No home-clone files changed.

2026-11-08T18:56Z: checkpoint f71e0f59 accidentally included eight receipt files containing absolute local script paths. A syntax error in the export check was followed by commit/push because the shell did not fail closed. No credential pattern was found, but this violates the no-absolute-path requirement. Raw receipts were immediately removed from the tracked tree while retaining their local bytes/hashes; portable exports and a mapping receipt replace them. Remote history is not rewritten. Subsequent shell mutation blocks use set -e; common.launch/artifact enforce relative workspace paths. A18 must retain this deviation rather than report a perfect historical PASS.
