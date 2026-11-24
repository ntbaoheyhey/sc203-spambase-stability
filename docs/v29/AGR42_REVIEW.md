# AGR42 — kiểm độc lập, cần sửa nguồn một lần

Đã nhập SHA 8482f30e789997c962c6c9bbc36cf8994e4967b8775591b042a2ffeafff866ff; OUTBOX đã xác nhận cùng SHA. Mẫu theo SHA chọn claims 1/3/5. SELF_CHECK không thay kiểm độc lập.

| Claim | Kết quả kiểm | Phạm vi được dùng |
|---|---|---|
| 1: LSD và normalization bắt buộc | PARTIAL: [README ví dụ](https://github.com/haoheliu/versatile_audio_super_resolution/blob/d312fbab9f0e94087d9f2802d03cf184353cc805/example/lsd_calculation_pitfall/README.md), Key Concepts/Scaling Approach/Results, hỗ trợ sensitivity với gain nhưng dựa vào giả định phần tần thấp không cần đổi. | Chỉ nhận sensitivity; bỏ chữ “bắt buộc” như quy tắc chung. |
| 3: boundary artifacts và LSD | UNSUPPORTED: “General Evaluation Notes” không có URL/section nhận dạng. Ví dụ hai file không phải thử nghiệm biên chunk. | Không dùng để nhận đã đo boundary effect. |
| 5: LSD/SDR đều nhạy gain | REJECT dạng không định nghĩa SDR. [Le Roux và cộng sự](https://arxiv.org/pdf/1811.02508v1), trang 2 §2.3, tách SI-SDR và metric phụ thuộc scale. | Không nhập các họ SDR thành một; phần perception chưa có nguồn. |

Đã yêu cầu correction1/1 qua AG_REQUESTS. Không đổi metric, gain preprocessing hoặc gate K/AudioSR từ file A. Cách kiểm này không chạy audio/metric; source PDF chỉ đọc văn bản. [Receipt](../../outputs/v29/provenance/agr42_review.json).

## 2026-11-18T09:55:26.897833+00:00 — correction1/1 đã đóng

Bản sửa nhập nguyên bytes SHA `7d954f582a3e2faa20bdbef2506aa1914a0bedde3a12cad901dde15e7cb6f61f`; OUTBOX cùng SHA, folder A không bị ghi. Mẫu SHA lại chọn1/3/5. Claim1 giữ gain sensitivity và giả định low-frequency invariance của demo; claim3 UNKNOWN đúng phạm vi vì demo không đo chunk boundary. Claim5 chỉ giữ SI-SDR loại global scale và SD-SDR có penalty scale theo [Le Roux §2.3](https://arxiv.org/html/1811.02508v1); bỏ mô tả spectral shape vì đây là waveform projection, không spectral metric. Perception/CI vẫn UNKNOWN. File sửa vẫn thiếu canonical URLs trực tiếp; review này cung cấp nguồn đã kiểm, không nhận SELF_CHECK. Không sửa lần hai, không đổi preprocessing/metrics/gate hoặc dùng claims ngoài phạm vi đã kiểm. [Receipt](../../outputs/v29/provenance/agr42_c1_review.json).
