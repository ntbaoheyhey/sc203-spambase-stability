# AGR32_SCORING_COVERAGE_CONSISTENCY_CORRECTED.md

## Audit kết quả (Sửa đổi)
Sau khi kiểm tra lại các dữ liệu metadata và báo cáo, dưới đây là các sửa đổi để làm rõ độ phủ và tình trạng các job:

1. **K1+ Độ phủ**: 24/64 nguồn đã hoàn tất scoring và thu kết quả, xác nhận trong `k1plus_scale_scoring_coverage_20261117T2103Z.json` (SHA256: `be2e51f22a3ea09f1bf2fe52a25ff59e603005f57c3a14910a8e939b2f38397e`).
2. **K2 Độ phủ**: Theo `k2_pilot_source_coverage_20261117T2115Z.json` (SHA256: `edc2bc9708d0cab8f211175ed6784c51baa04ed4e49c22e7f6a11382637a4c60`), hai job (p0 và p1) đang ở trạng thái `RUNNING`. Các nguồn mới được gán cho các job này, và chỉ sau khi cả hai job này hoàn tất, hệ thống mới đạt được 4/8 nguồn chọn (selection) và 4/8 nguồn xác nhận (confirmation) cho mỗi nửa (theo cấu hình shard `pilot_source_ids[part::4]`).
3. **Giới hạn kết luận R2**: Các báo cáo trong `BAO_CAO_MENTOR_R2.md` (SHA256: `4b7ee1e394cd314aadfe667acfec949a8b7e9ee60586107f2dfa108401fabb76`) và `PAPER_DECISION.md` (SHA256: `780b2f3ac31974abb0d4456cc6066100af551462489fd13658269d453d32eb70`) đều thống nhất: dữ liệu hiện tại chỉ dừng ở mức pilot/exploratory, chưa đủ để xác nhận một WIN cho nghiên cứu hoặc kết luận cuối cùng cho việc ứng tuyển vào venue A*/A hoặc Q1/Q2.

## SELF_CHECK
1. K1+ 24/64 nguồn covered? PASS (Dẫn từ JSON).
2. K2 p0/p1 RUNNING, cần chờ hoàn tất mới đủ 4/8 selection/confirmation? PASS (Dẫn từ JSON).
3. R2/PAPER_DECISION đánh giá pilot/exploratory, chưa WIN/kết luận cuối? PASS (Dẫn từ file SHA).
