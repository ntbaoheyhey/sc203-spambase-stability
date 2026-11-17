# AGR32_SCORING_COVERAGE_CONSISTENCY.md

## Audit kết quả
Các báo cáo R2 và các file JSON độ phủ đã diễn đạt đúng tình trạng độ phủ:

1. K1+ xác nhận độ phủ là 24/64 nguồn (16 pilot + 8 mới) trong `k1plus_scale_scoring_coverage_20261117T2103Z.json`. Các báo cáo không tuyên bố đây là độ phủ toàn bộ scale hoặc kết quả hoàn tất.
2. K2 xác nhận các job đang chạy chỉ phủ 4/8 nguồn chọn (selection) và 4/8 nguồn xác nhận (confirmation) theo `k2_pilot_source_coverage_20261117T2115Z.json`. Phân chia này được diễn đạt là chưa đủ để ra verdict pilot.
3. R2/PAPER_DECISION diễn đạt đúng mức độ bằng chứng: các kết quả hiện tại là exploratory/pilot, chưa đủ xác nhận cho một WIN hoặc kết luận cuối cùng cho venue A*/A.

## Bằng chứng kiểm chứng
- K1+ json: `k1plus_scale_scoring_coverage_20261117T2103Z.json` (SHA256: `be2e51f22a3ea09f1bf2fe52a25ff59e603005f57c3a14910a8e939b2f38397e`).
- K2 json: `k2_pilot_source_coverage_20261117T2115Z.json` (SHA256: `edc2bc9708d0cab8f211175ed6784c51baa04ed4e49c22e7f6a11382637a4c60`).
- R2/PAPER_DECISION: `docs/v28/PAPER_DECISION.md` (SHA256: `780b2f3ac31974abb0d4456cc6066100af551462489fd13658269d453d32eb70`).

Không tự kiểm toàn bộ output hashes, chỉ đọc receipt đã cung cấp.

## SELF_CHECK
1. Claim K1+ covered 24/64 sources? PASS (Verified in `k1plus_scale_scoring_coverage_20261117T2103Z.json`).
2. Claim K2 covers only 4/8 selection/confirmation? PASS (Verified in `k2_pilot_source_coverage_20261117T2115Z.json`).
3. Claim R2/PAPER_DECISION acknowledges pilot/exploratory nature? PASS (Verified in `PAPER_DECISION.md`).
