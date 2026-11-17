# Khung quyết định paper — chưa chốt K, V hay K+V

Đây là khung đọc bằng chứng trước các verdict còn thiếu, không phải quyết định chọn phương pháp. Mục tiêu vẫn là CORE A*/A hoặc SCImago Q1/Q2. Xếp hạng đã kiểm theo năm/ngành ở [VENUE_EVIDENCE.md](VENUE_EVIDENCE.md); đạt mức xếp hạng không dự báo khả năng nhận bài.

## Bằng chứng hiện có

- K1+ có pilot SCALE_TO_64, chưa WIN; inference đủ cohort đã khóa, scoring và scale non-inferiority chưa đủ. [Receipt inference](../../outputs/v28/provenance/k1plus_inference64_complete.json), [pilot verdict](../v27/K1PLUS_PILOT_VERDICT.md).
- K4 là kết quả khám phá INCONCLUSIVE; K6/K2/K3/K5 chưa có pilot verdict đầy đủ. [Audit](../v26/PIPELINE_AUDIT.md). Không gộp nhiều cửa sổ hoặc candidate rows thành nguồn độc lập.
- V0 đã chạy codec/separator diagnostic nhưng chưa có gate verdict. [V_TRACK.md](V_TRACK.md). Không mở pilot bằng giả định rằng tách stem sẽ giúp; không gọi pseudo-vocal gain là chữa robotic.
- Clock geometry/shortfall đã có prior art upstream. [Đối chiếu PR5](../v27/UPSTREAM_PRIOR_ART.md). Contribution có thể nằm ở việc cô lập cơ chế, paired evidence và phạm vi tổng quát đã kiểm; không nhận phát hiện đầu tiên của clock fix.

- A²SB đã có stepwise MultiDiffusion cho audio restoration; novelty K7b phải nằm ở evidence hoặc adaptation cụ thể đã chứng minh, không ở ý tưởng consensus chung. [Nguồn/code đã kiểm](../v26/learn/K7_PRIOR_ART_UPDATE.md).

## Quy tắc tổng hợp sau verdict

| Tuyến | Bằng chứng cần có trước khi lựa chọn | Giới hạn phải giữ |
|---|---|---|
| K riêng | Ít nhất một kết quả scale đạt prereg, cơ chế và runtime rõ; giữ các K âm; kiểm generality trên model mở khác sau WIN | Sửa một implementation đơn lẻ chưa tự đủ cho venue mục tiêu; long proxy không là full-song tự nhiên |
| V riêng | Diagnostic GO, pilot độc lập có baseline SonicMaster và scale xác nhận theo prereg mới khóa trước outcome | Separate/process đã có prior art; pseudo-reference không là true stem hoặc perceptual validation |
| K+V | Cả hai tuyến có bằng chứng góp vào cùng câu hỏi khoa học về pipeline/latent bottleneck, với controls phân biệt cơ chế | Không ghép hai thí nghiệm chỉ để tăng số mục; không bỏ kết quả âm của tuyến không được chọn |

Nếu V0 KILL, đóng đúng tuyến đã thử và xem K với kết quả âm V như giới hạn thiết kế; không kết luận mọi separator vô ích. Nếu không có K đạt WIN và V cũng thiếu gain xác nhận, ghi rõ chưa đủ bằng chứng cho bài can thiệp theo mục tiêu. Một bài audit kết quả âm vẫn cần contribution tổng quát và validation riêng; không tự hạ gate để có paper.

## Phần còn thiếu

Ưu tiên verdict từ các package hiện có, scale uncertainty và non-inferiority, rồi kiểm generality được gate cho phép. M1/W4 chỉ đóng appendix mô tả. F8 vẫn trống: official test chưa được đánh giá; panel192 không được dùng để chọn tuyến. Khi bằng chứng đủ, thay khung này bằng quyết định cụ thể và cập nhật R2, audit, CHAT_OUTBOX và handoff cùng nguồn kết quả.
