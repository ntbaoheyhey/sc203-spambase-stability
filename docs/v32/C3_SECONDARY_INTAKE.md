# C1 tiếp nhận kiểm chứng các aggregate H2-Q, H3, H4 và H7

C3 gửi C3-012 tại commit `c7679aaab5a3e56edf0a4028d529e05561b89b8c`. C1 đã kiểm 669 input pins của bốn job, nguyên bytes mã tại submission `da5a5135509f31c00c380b83aaf761d928fbf1e4`, payload giải mã bằng AST và dữ liệu gốc tương ứng. API xác nhận cả bốn exact refs COMPLETE, private version 1 và source SHA khớp. [Receipt C1](../../outputs/v32/provenance/c3_secondary_intake.json); [báo cáo C3 tại pin bất biến](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/c7679aaab5a3e56edf0a4028d529e05561b89b8c/docs/lanes/c3/SECONDARY_VERIFICATION.md).

| Nghiên cứu | Đối chiếu MATCH_INDEPENDENT | Phạm vi tiếp nhận |
|---|---:|---|
| H2-Q | 144 | Mean/CI scalar và logic superiority/bốn scalar NI ở sáu độ dài |
| H3 | 48 | AudioSR/Resemble giữ NULL theo scalar rules; Resemble whole ViSQOL NI FAIL cả raw/aligned |
| H4 | 72 | P/C/I đều UNRESOLVED; adjusted intervals và NO_RESOLVED_MECHANISM khớp |
| H7 | 12 | Tổng hợp saved distances; 384 channel-RMS checks và 12 nhãn CONCORDANT_SIGN khớp |

Tổng 276 đối chiếu không phải 276 thí nghiệm hay cohort độc lập. Phép tính của C3 chạy trên Kaggle; C1 chỉ kiểm byte, hash, AST, identity và flags, không chạy metric/bootstrap trên Mac. C3 báo thêm 186 numeric mappings trong ledger; C1 đã kiểm hash bốn source documents và receipt mapping, chưa tái thực hiện riêng toàn bộ phép gắn từng token vào ledger.

H2-Q chưa được chứng nhận toàn bộ five-gate WIN: FAD độc lập nằm ngoài lần kiểm này. H3 không xác nhận Apollo structural identity hay runtime qua bốn job này. H7 không phải waveform-to-Zimtohrli rescoring hoặc validation cảm nhận. Các subgroup/no-vocal/head-tail của **test60** cũng không nằm trong lần kiểm H này; [primary test60](C3_TEST60_INTAKE.md) có receipt riêng.

Giữ nguyên C1 point/CI/verdict, cohort, seed và estimator. Ba sai khác điểm FAD vẫn được báo tại [FAD intake](C3_FAD_INTAKE.md); chúng không được đổi thành PASS do kiểm scalar. Nội dung được dẫn tại commit bất biến, chưa merge thêm lane C3 và chưa mở full harness, Method B hoặc F8. Các report/PDF đã reviewed giữ nguyên.
