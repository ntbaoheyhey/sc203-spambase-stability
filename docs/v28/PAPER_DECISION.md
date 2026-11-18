# Quyết định paper tạm thời — ưu tiên K, V0 là kết quả âm

Đã đọc và kiểm hash V0 aggregate: KILL_V0_TESTED_ROUTE. Ưu tiên K cho tuyến can thiệp; giữ V0 như kết quả âm có controls. Chưa có đủ bằng chứng chọn một phương pháp K hoặc cam kết venue; không mở V1 sau gate thất bại. Mục tiêu vẫn là CORE A*/A hoặc SCImago Q1/Q2. Xếp hạng đã kiểm theo năm/ngành ở [VENUE_EVIDENCE.md](VENUE_EVIDENCE.md); đạt mức xếp hạng không dự báo khả năng nhận bài.

## Bằng chứng hiện có

- K1+ có pilot SCALE_TO_64, chưa WIN; inference đủ cohort đã khóa, scoring và scale non-inferiority chưa đủ. [Receipt inference](../../outputs/v28/provenance/k1plus_inference64_complete.json), [pilot verdict](../v27/K1PLUS_PILOT_VERDICT.md).
- K6 oracle KILL: đóng input/self-ref; K5 chọn R10 và SCALE_TO_64 theo point gate yếu, chưa WIN. [K6](K6_PILOT_VERDICT.md), [K5](K5_PILOT_VERDICT.md). K4 là kết quả khám phá INCONCLUSIVE; K2/K3 chưa đủ pilot verdict. [Audit](../v26/PIPELINE_AUDIT.md). Không gộp nhiều cửa sổ hoặc candidate rows thành nguồn độc lập.
- V0 đủ diagnostic8, KILL_V0_TESTED_ROUTE: raw degraded pseudo-vocal ΔPQ −0,231125 [−0,514142; +0,055907] vượt point-loss margin −0,05, dù ΔViSQOL +0,170118 [+0,082056; +0,301883]. CI PQ cắt 0; quyết định dùng point gate đã khóa. [V_TRACK và nguồn](V_TRACK.md). Không mở V1 hoặc claim mọi separator thất bại.
- Clock geometry/shortfall đã có prior art upstream. [Đối chiếu PR5](../v27/UPSTREAM_PRIOR_ART.md). Contribution có thể nằm ở việc cô lập cơ chế, paired evidence và phạm vi tổng quát đã kiểm; không nhận phát hiện đầu tiên của clock fix.

- A²SB đã có stepwise MultiDiffusion cho audio restoration; novelty K7b phải nằm ở evidence hoặc adaptation cụ thể đã chứng minh, không ở ý tưởng consensus chung. [Nguồn/code đã kiểm](../v26/learn/K7_PRIOR_ART_UPDATE.md).

## Quy tắc tổng hợp sau verdict

| Tuyến | Bằng chứng cần có trước khi lựa chọn | Giới hạn phải giữ |
|---|---|---|
| K riêng | Ít nhất một kết quả scale đạt prereg, cơ chế và runtime rõ; giữ các K âm; kiểm generality trên model mở khác sau WIN | Sửa một implementation đơn lẻ chưa tự đủ cho venue mục tiêu; long proxy không là full-song tự nhiên |
| V riêng | Diagnostic GO, pilot độc lập có baseline SonicMaster và scale xác nhận theo prereg mới khóa trước outcome | Separate/process đã có prior art; pseudo-reference không là true stem hoặc perceptual validation |
| K+V | Cả hai tuyến có bằng chứng góp vào cùng câu hỏi khoa học về pipeline/latent bottleneck, với controls phân biệt cơ chế | Không ghép hai thí nghiệm chỉ để tăng số mục; không bỏ kết quả âm của tuyến không được chọn |

V0 đã KILL: đóng đúng tuyến đã thử và xem K với kết quả âm V như giới hạn thiết kế. V riêng và K+V như hai phương pháp có lợi chưa được hỗ trợ. Không kết luận mọi separator vô ích. Nếu không có K đạt WIN và V cũng thiếu gain xác nhận, ghi rõ chưa đủ bằng chứng cho bài can thiệp theo mục tiêu. Một bài audit kết quả âm vẫn cần contribution tổng quát và validation riêng; không tự hạ gate để có paper.

## Phần còn thiếu

Ưu tiên verdict từ các package hiện có, scale uncertainty và non-inferiority, rồi kiểm generality được gate cho phép. M1/W4 chỉ đóng appendix mô tả. F8 vẫn trống: official test chưa được đánh giá; panel192 không được dùng để chọn tuyến. Khi bằng chứng đủ, thay khung này bằng quyết định cụ thể và cập nhật R2, audit, CHAT_OUTBOX và handoff cùng nguồn kết quả.

Độ phủ đã kiểm tại 2026-11-18T04:14:07.865229+00:00: K1+ 44/64, K5 44/64 và K2 8/16 nguồn theo [receipt hiện hành](../../outputs/v28/provenance/scoring_coverage_v28b.json). K2 vẫn chỉ có 4/8 selection và 4/8 confirmation; không chọn arm hoặc kết luận pilot trên tập này. Các shard decision còn lại theo dispatcher duy nhất; không dùng partial cohort để viết scale verdict. K3 giữ primary full/last3; common p0 đã DONE không tính lại. Ruling PASS_NUMERICAL mở gate kỹ thuật trước decision-scale outcome, exact FAIL lịch sử giữ nguyên.

**Đánh giá hiện tại: chưa đủ bằng chứng cho bài can thiệp ở mức A*/A hoặc Q1/Q2.** Đây là đánh giá hồ sơ bằng chứng hiện có, không phải KILL khoa học cho các phương pháp chưa chấm đủ. Hoàn tất p0/p1 K2 chưa mở K7/generality. Ruling [v28b](../../outputs/v28/provenance/decision_parity_v28b_ruling.json) mở gate kỹ thuật trước decision-scale outcome; dispatcher đã submit K1+ theo package đã commit. Các gate khoa học giữ nguyên; số liệu còn thiếu phải thu đủ trước verdict.

[Bản nháp kết quả](PAPER_RESULTS_DRAFT.md) đã tách K1+ pilot khỏi scale, giữ K6/V0 âm, K4 khám phá và credit PR5. [Ghi chú numerical reproducibility](NUMERICAL_REPRODUCIBILITY.md) nêu phạm vi fixture một nguồn và giới hạn mixed profiles. K3 primary full còn thiếu; common đã DONE không tính lại, pooled common CI/FAD chưa có. AGR34/AGR35 đã nhập đúng SHA và kiểm ba claim mỗi file, đóng sau vòng sửa 1/1. Chỉ giữ facts hẹp có nguồn độc lập; chưa có bằng chứng SkipChunk trên model thứ hai. [Review và cửa sổ nộp đã công bố](AG34_AG35_REVIEW.md) loại claim fix thiếu nguồn và khuyến nghị JAES 8 trang; không dùng lịch 2026 làm lịch nộp mới.
