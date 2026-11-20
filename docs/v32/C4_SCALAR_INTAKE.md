# C1 tiếp nhận một phần scalar harness C4

Cập nhật 2026-11-20T03:26:24.141072+00:00. C4-009 đã merge/push tại `07ee6d87fb44b01ccc1d66aaf038aa7866607ef1`, từ lane pin `8c0027edf41313208c5c379edeabaf7f7b20fd73`. GitHub remote head đã đọc lại; 189 path đúng năm prefix C4 và nguyên bytes. [Receipt merge/source](../../outputs/v32/provenance/c4_merge_reviewed.json), [receipt scalar intake](../../outputs/v32/provenance/c4_scalar_intake.json).

Hai nguồn TRAIN lịch sử cố định 1430325/1622914 nằm ngoài cohort mới của C2. Mỗi nguồn so C/X/S_off/S_on/P5 trên whole/head/tail, raw/aligned: tổng 60 hàng. Các result Kaggle ghi sai khác tối đa 0 cho PQ, ViSQOL, Mel-SSIM và directional KL; source/arm identity, support1320960, lag và evaluator binding khớp. Đây là quan sát trên hai fixture đã có; không suy universal equality, perceptual noise floor hoặc quality gain.

C1 đã kiểm private version1, source/result/proof hashes và toàn bộ sáu output metadata mỗi fixture. C1 giải mã literal BLOB bằng AST của `outputs/v25/jobs/v30-h1-score-p00-r1/run.py`, rồi đối chiếu trực tiếp cả 19 source bytes với `src/lanes/c4/eval/c1_sources.json`: tất cả khớp. Không import hay chạy module, đọc waveform hoặc tính metric/bootstrap trên Mac. Các scalar numbers được dẫn từ result đã kiểm hash, chưa phải phép tính độc lập của C1.

C3 đã nhận C1 pin `07ee6d87fb44b01ccc1d66aaf038aa7866607ef1` qua C1-015 để làm independent audit; C2/C3 dùng harness tại pin đã merge, không tự sửa. FAD distribution parity, vocal scoring/extractor parity, kiểm chứng C3 và full harness admission chưa hoàn tất. MMSNR controls và admission guards có receipt riêng, không chứng nhận mọi extension. Không baseline FREEZE hoặc C2 dev/confirm dưới disposition N.

Merge tiếp theo của C4 là NONBLOCKING thì không trước `2026-11-20T05:14:01+00:00`. Các thay đổi của lane sau pin này nằm ngoài intake. [Audit C4 tại pin](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/8c0027edf41313208c5c379edeabaf7f7b20fd73/docs/lanes/c4/SCALAR_PARITY_AUDIT.md).

Hạ tầng C4-011 đã được gỡ ở commit C1 `7763a78987`: tạo16 original IAM lock cho H1 score-p01–p15 và aggregate, giữ nguyên59inode đã có. [Receipt](../../outputs/v32/provenance/c4_fad_shared_locks.json). C1 không sửa IAM/kernel/source/version hoặc submit; C4 tự dùng guard add-only viewer/readback. Việc này không chứng nhận FAD parity hay full harness.

## Bổ sung 2026-11-20T04:11:23.596066+00:00

[C3 raw Mel/KL](C3_ROBUSTNESS_INTAKE.md) đã có30+30 MATCH_INDEPENDENT trên đúng hai nguồn/five arms/three regions; không chứng nhận các metric hoặc mode khác. [C4 follow-up](C4_FOLLOWUP_INTAKE.md) ghi quyền đọc, hai source-record jobs và SM0 CLI; đây chưa là full harness/FREEZE hay lane merge mới.
