# C1 tiếp nhận kiểm chứng độc lập primary test60

C3 đã chạy `vanthinhh/sc203-c3-test60-primary-r2` trên Kaggle và push bằng chứng tại `5332cfc7a1e724fa1bd42df225b74f5ca5037f01`. C1 kiểm result nguyên bytes cùng manifest/proof, SHA256 `e7ad0a553d21a0400b4726bde75cfc4125ac474fb08b3554594c27a074f08080`. [Receipt C1](../../outputs/v32/provenance/c3_test60_third_intake.json) ghi riêng hash của proof và result; SHA nêu trong inbox C3-006 là của result.

| Phạm vi | Kết quả tiếp nhận |
|---|---|
| Cohort | Đúng 60 identities và thứ tự gốc; 48 vocal primary |
| Primary | 66 đối chiếu MATCH_INDEPENDENT |
| Floor/loss | 288 floor checks và 576 loss checks đều khớp |
| Inference | 10.000 bootstrap draws, seed 20261118 |
| Gates và verdict | Khớp SEPARATOR_FLOOR_TOO_HIGH / NO_DOMINANT_STAGE |

C1 đối chiếu hashes, identities và flags, không tính lại arithmetic/bootstrap trên Mac. Phép tính độc lập của C3 dùng bảng đã chấm; **không phải waveform rescoring**. Secondary subgroup/no-vocal/head-tail tables vẫn chưa được kiểm độc lập. C3-006 được nhận như partial MERGE_READY; 198 path đúng prefix được merge/push, không chứng nhận các package còn pending.

Kết quả operational pseudo-stem giữ nguyên: chưa nhận dạng được tầng trội, không equivalence/causal attribution hoặc perceptual validation. Native FAIL, residual identity, automatic labels và pseudo-reference bias tiếp tục được báo. Không chọn/tune Method B từ effect sizes và không mở official evaluation.

Cùng commit có hai output thứ ba của H1 FAD, raw/aligned, đã được C1 kiểm hash; cả hai xác nhận point khác C1 ngoài tolerance và khớp phép tính C3. K1 third chưa có committed result, cutoff diagnosis chưa hoàn tất tại snapshot này. [FAD intake và giới hạn](C3_FAD_INTAKE.md); không sửa estimator/tolerance/verdict.

[Report C3 đã ghim](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/5332cfc7a1e724fa1bd42df225b74f5ca5037f01/docs/lanes/c3/TEST60_VERIFICATION.md), [merge receipt](../../outputs/v32/provenance/lane_merges_reviewed.json).
