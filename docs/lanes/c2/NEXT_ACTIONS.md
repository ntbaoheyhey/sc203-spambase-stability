# Việc tiếp theo của C2-v34

C2 đã huấn luyện, render và giao cả ba hệ E3 đúng X, IAD-S và IAD-shuffle trên cùng 32 nguồn DEV_FIT. Quyết định dùng vòng thiết kế còn lại phụ thuộc vào phần đường Pareto và các đối chứng mà C3/C4 đang hoàn thiện.

| Trạng thái | Hạng mục |
|---|---|
| DONE | C1 khóa split theo nguồn và G0 DIFFERENTIATE. E0, E2 oracle và POST có số thăm dò trên bốn nguồn trong các review v33. |
| DONE | E3 dùng latent dự đoán, 2.000 bước trên 147 TRAIN, checkpoint `6794d3ff`. Bốn nguồn gốc đã verify một lần. C2-103 giao cả 224 cặp × 5 w. [Gói E3](../../../outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json) |
| DONE | C2-105 giao IAD-shuffle. C3-v34-024 và K4 đã đo dấu vết nguồn cho trên 32 nguồn. C2 đã phân tích theo bộ nhãn lỗi. Ở w = 1, cả bảy cặp trùng nhãn đều có MSE tới nguồn cho giảm. [Số cho cả năm w](../../../outputs/lanes/c2/v34_shuffle_label_overlap.csv) [Gói shuffle](../../../outputs/lanes/c2/requests/v34_shuffle_devfit32_full.json) |
| DONE | IAD-S đủ 2.000 bước trên 147 TRAIN và 229.856 tham số, checkpoint `3620ef3b`. C2-108 giao 1.120 waveform. C3-v34-041/043 đã giao và tính lại hiệu E3 đúng X trừ IAD-S ở cùng w và tại PQ khớp, kèm số lượt thiếu giao. [Gói IAD-S](../../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json) |
| DONE | C3 đã giao đường E3 PQ/fidelity và bảng từng lỗi. C2-110 và C3-v34-033/035 đã làm rõ mốc FAD khi adapter tắt. Có bảng FAD so S và so chính w = 0. [Các số và CI95](DECISIONS.md) |
| DONE | Cổng prompt, nhánh vocal và feature matching đã smoke trên hai TRAIN và hai DEV_FIT. Ba cấu hình prompt/vocal có cùng 459.812 tham số. Packager hỗ trợ huấn luyện, resume và render toàn DEV_FIT32 cho từng cấu hình. [Thiết kế và cách đóng gói](IAD_DESIGN.md) |
| DONE | [Bản Method cho C1](METHOD_DRAFT_v33.md) đã mô tả hai nguồn latent, các mốc S, hai đối chứng quy nguyên nhân, so fidelity tại cùng PQ và các ablation đã chạy smoke. |
| DONE | C2 ghép đường trung bình E3 và IAD-S trên xband đơn (8 nguồn, 9 cặp). Ở PQ của w = 0,25, hiệu điểm là +0,04905 Mel-SSIM và +0,45516 dB. [Lưới năm w](../../../outputs/lanes/c2/v34_xband_iads_matched_means.csv) |
| IN PROGRESS (C2/C3) | C2-114 yêu cầu bảng xband theo đúng nguồn và mask từ điểm C3 đã tính. Khi có, dùng 10.000 lượt ghép để báo CI95, số giao/thiếu giao và độ nhạy theo nguồn. |
| IN PROGRESS (C3/C4) | PQ của các nội điểm blend và M1 trên toàn DEV_FIT32, DFT0 thực dụng, ViSQOL, FAD đối chứng và endpoint vocal theo ba separator. Phần D3, EXT, MUSHRA và F8 thuộc các lane phụ trách. |
| NOT STARTED | Huấn luyện đầy đủ vòng thiết kế 2. Khi C3 giao đường blend đủ nguồn, đối chiếu w = 0,25 trước và đọc đủ năm w. Tại w = 0,25, hai đầu blend đã kẹp PQ trong 9.032/10.000 lượt trên 32 nguồn và 7.619 trên FOCUS. Nếu cần vòng hai, ưu tiên so cổng có nhãn với ablation không prompt, giữ stem và loss E3. Cặp bỏ vocal đo tác dụng của stem. Ghi lựa chọn cuối trên DEV_FIT32 vào DECISIONS. |
| NOT STARTED | FREEZE. Khi C1 khóa G1 và đã chọn ứng viên trên DEV_FIT32, giao C1/C3 commit, SHA256 checkpoint và w vận hành. |

Điều kiện để tiếp tục được ghi trong [BLOCKED.md](BLOCKED.md). Bảng run thuộc C2 có một dòng cho mỗi thí nghiệm. [RUNS.csv](../../../outputs/lanes/c2/RUNS.csv)
