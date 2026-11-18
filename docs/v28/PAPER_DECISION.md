# Quyết định paper tạm thời — ưu tiên v29 localisation, K chạy nền

Đã đọc và kiểm hash V0 aggregate: KILL_V0_TESTED_ROUTE. Theo mentor18/11, ưu tiên v29 định vị lỗi vocal; K tiếp tục nền, V0 giữ kết quả âm có controls. v29 không mở lại split-before-codec. Chưa có đủ bằng chứng chọn một phương pháp K hoặc cam kết venue; không mở V1 sau gate thất bại. Mục tiêu vẫn là CORE A*/A hoặc SCImago Q1/Q2. Xếp hạng đã kiểm theo năm/ngành ở [VENUE_EVIDENCE.md](VENUE_EVIDENCE.md); đạt mức xếp hạng không dự báo khả năng nhận bài.

## Bằng chứng hiện có

- K1+ có pilot SCALE_TO_64, chưa WIN; inference đủ cohort đã khóa, scoring64 đã đủ, aggregate scale non-inferiority chưa có verdict. [Receipt inference](../../outputs/v28/provenance/k1plus_inference64_complete.json), [pilot verdict](../v27/K1PLUS_PILOT_VERDICT.md).
- K6 oracle KILL: đóng input/self-ref; K5 chọn R10 và SCALE_TO_64 theo point gate yếu, chưa WIN. [K6](K6_PILOT_VERDICT.md), [K5](K5_PILOT_VERDICT.md). K4 là kết quả khám phá INCONCLUSIVE; K2/K3 chưa đủ pilot verdict. [Audit](../v26/PIPELINE_AUDIT.md). Không gộp nhiều cửa sổ hoặc candidate rows thành nguồn độc lập.
- V0 đủ diagnostic8, KILL_V0_TESTED_ROUTE: raw degraded pseudo-vocal ΔPQ −0,231125 [−0,514142; +0,055907] vượt point-loss margin −0,05, dù ΔViSQOL +0,170118 [+0,082056; +0,301883]. CI PQ cắt 0; quyết định dùng point gate đã khóa. [V_TRACK và nguồn](V_TRACK.md). Không mở V1 hoặc claim mọi separator thất bại.
- Clock geometry/shortfall đã có prior art upstream. [Đối chiếu PR5](../v27/UPSTREAM_PRIOR_ART.md). Contribution có thể nằm ở việc cô lập cơ chế, paired evidence và phạm vi tổng quát đã kiểm; không nhận phát hiện đầu tiên của clock fix.

- A²SB đã có stepwise MultiDiffusion cho audio restoration; novelty K7b phải nằm ở evidence hoặc adaptation cụ thể đã chứng minh, không ở ý tưởng consensus chung. [Nguồn/code đã kiểm](../v26/learn/K7_PRIOR_ART_UPDATE.md).

## Quy tắc tổng hợp sau verdict

| Tuyến | Bằng chứng cần có trước khi lựa chọn | Giới hạn phải giữ |
|---|---|---|
| K riêng | Ít nhất một kết quả scale đạt prereg, cơ chế và runtime rõ; giữ các K âm; kiểm generality trên model mở khác sau WIN | Sửa một implementation đơn lẻ chưa tự đủ cho venue mục tiêu; long proxy không là full-song tự nhiên |
| v29 localisation | TRAIN chọn≥2 separator, cohort60/prereg khóa trước outcome; contrast vượt empirical envelope và concordance raw/aligned | Pseudo-reference không true stem; S−Cv không cô lập transformer; không WIN hoặc tune test |
| K+V | Cả hai tuyến có bằng chứng góp vào cùng câu hỏi khoa học về pipeline/latent bottleneck, với controls phân biệt cơ chế | Không ghép hai thí nghiệm chỉ để tăng số mục; không bỏ kết quả âm của tuyến không được chọn |

V0 đã KILL: đóng đúng tuyến đã thử và xem K với kết quả âm V như giới hạn thiết kế. V riêng và K+V như hai phương pháp có lợi chưa được hỗ trợ. Không kết luận mọi separator vô ích. Nếu không có K đạt WIN và V cũng thiếu gain xác nhận, ghi rõ chưa đủ bằng chứng cho bài can thiệp theo mục tiêu. Một bài audit kết quả âm vẫn cần contribution tổng quát và validation riêng; không tự hạ gate để có paper.

## Phần còn thiếu

Ưu tiên learning/prereg/TRAIN selection cho v29, rồi localisation subset 60 đã khóa. K aggregates tiếp tục nền, generality chỉ khi gate cho phép. M1/W4 chỉ đóng appendix mô tả. F8 vẫn trống: chỉ test60 đã khóa được phép localisation theo ruling18/11; phần còn lại không chạm. Panel192 không chọn tuyến/separator/ngưỡng. Khi bằng chứng đủ, thay khung này bằng quyết định cụ thể và cập nhật R2, audit, CHAT_OUTBOX và handoff cùng nguồn kết quả.

Độ phủ đã kiểm: K1+/K5 score64/64, owner aggregates RUNNING; K2 đủ16/16, selection8/confirmation8, aggregate PREPARED. [Receipt](../../outputs/v28/provenance/scoring_coverage_v28b.json). K3 full còn chấm; common p0 đã DONE giữ nguyên, pooled common INCOMPLETE. Ruling PASS_NUMERICAL mở gate kỹ thuật trước outcome decision-scale, không đổi khoa học.

**Đánh giá hiện tại: chưa đủ bằng chứng cho bài can thiệp ở mức A*/A hoặc Q1/Q2.** Đây là đánh giá hồ sơ bằng chứng hiện có, không phải KILL khoa học cho các phương pháp chưa chấm đủ. Đủ score K2 cũng không tự mở K7/generality. Ruling [v28b](../../outputs/v28/provenance/decision_parity_v28b_ruling.json) mở gate kỹ thuật trước decision-scale outcome; dispatcher đã submit K1+ theo package đã commit. Các gate khoa học giữ nguyên; số liệu còn thiếu phải thu đủ trước verdict.

[Bản nháp kết quả](PAPER_RESULTS_DRAFT.md) đã tách K1+ pilot khỏi scale, giữ K6/V0 âm, K4 khám phá và credit PR5. [Ghi chú numerical reproducibility](NUMERICAL_REPRODUCIBILITY.md) nêu phạm vi fixture một nguồn và giới hạn mixed profiles. K3 primary full còn thiếu; common đã DONE không tính lại, pooled common CI/FAD chưa có. AGR34/AGR35 đã nhập đúng SHA và kiểm ba claim mỗi file, đóng sau vòng sửa 1/1. Chỉ giữ facts hẹp có nguồn độc lập; chưa có bằng chứng SkipChunk trên model thứ hai. [Review và cửa sổ nộp đã công bố](AG34_AG35_REVIEW.md) loại claim fix thiếu nguồn và khuyến nghị JAES 8 trang; không dùng lịch 2026 làm lịch nộp mới.

## Trạng thái v29 sau hai TRAIN screens

[Learning](../v29/LEARNING_v29.md), [prereg](../v29/PREREG_LOCALISATION.md), [audit cohort](../../outputs/v29/provenance/cohort_metadata_audit.json) đã có. TRAIN24 không trùng test60; audit960 version records, không metric mới. Chưa chọn separator bằng TRAIN, chưa có outcome localisation. Đích A*/A hoặc Q1/Q2 không đổi; observational localisation cần limitations và controls, không được nâng thành causal diagnosis hoặc validated robotic label.

HTDemucs r2 và SCNet-small r1 đã COMPLETE đủ24 nguồn, mỗi job31 output hashes PASS. Cả hai chỉ FAIL native_resum: max d lần lượt 0.650959 và 0.637129, vượt ngưỡng0,30 đã khóa; các screen khác PASS. Mel-RoFormer r1 đang chạy. Không thể có ít nhất hai separator qua screen trong shortlist này, nên test60 giữ đóng; chưa có aggregate selection receipt hoặc localisation contrast. Không nới ngưỡng, đổi checkpoint hoặc ép mixture consistency sau outcome. [HTDemucs](../../outputs/v29/provenance/htdemucs_screen_verified.json), [SCNet](../../outputs/v29/provenance/scnet_small_screen_verified.json). AGR36–38 đã nhập và kiểm ba claim/file; yêu cầu sửa duy nhất đã giao, chưa nhận claims thiếu nguồn vào paper. [Review](../v29/AG36_38_REVIEW.md).
