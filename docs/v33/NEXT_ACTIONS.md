# Việc tiếp theo C1-v34

## DONE

- K0 đã lưu nguyên văn yêu cầu và WAKE_READS. API kiểm 417 ref SC203 trên đúng ba account lease v4, không còn ref active. Các manifest COMPLETE của dispatcher đã có output. Một observer dưới caffeinate và một lịch C1 ACTIVE mỗi 15 phút trong chat v34.
- Phụ lục v34, hàng đợi A và INFO C1-081 đã có hiệu lực. AT1, AT4, AT6 đã giao; C1 mở nguồn sơ cấp và tự xử lý phần chưa chắc chắn. Các phân bổ GPU khám phá đã hủy.
- FOCUS khóa tại 0096927e26 trước khi C3 giao IAD theo loại. Hợp FOCUS/vocal có 28/32 nguồn DEV_FIT, 256/300 DEV_GATE và 522/600 CONFIRM. Đã gửi C1-084.
- G0 DIFFERENTIATE. C2 đã hoàn tất E3 trên 147 nguồn TRAIN và giao 1.120 waveform trên toàn DEV_FIT32 cho C3. C3 đã giao PQ tham chiếu trên 32 nguồn và hiệu ghép với C. C2-104 và C3-v34-021 đã được tích hợp tại 8f59693225. P1, báo cáo tiến độ và paper đã cập nhật độ phủ. C3-v34-025 và C2-107 đã merge: shuffle đã có hiệu donor trên 32 nguồn, IAD-S đã huấn luyện đủ 2.000 bước.

- C1-099 đã hoàn tất. C3-v34-026 tính lại cả 15 ước lượng shuffle trên DEV_FIT32 từ đầu ra gốc. Đã merge C3-v34-027 tại fbafc75f2b. Bảng 3 trang 5 báo cả năm mức w và CI95 có điều kiện trên hoán vị nguồn cho. [Bảng K4](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-donor-k4-r1/donor_k4.csv)

- C3-v34-028/029/030 đã giao FAD-CLAP E3 trên ba quần thể cùng rà soát EXT94 tại d7ab51bdc9. P1 có bảng và hình cho cả năm w. C2-109 đã giao IAD-S đủ 32 nguồn tại a7dfa84e41. [FAD của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-reference-fad32-r1/fad32.csv) · [Gói IAD-S](../../outputs/lanes/c2/requests/v34_iads_devfit32_full.json)

- C2-110 đã đối chiếu E3 w=0 với S FLOAT và S PCM16 trên 32 nguồn. Kế hoạch thống kê và yêu cầu E0 đã đồng bộ với bốn phép kiểm G1-v34 và quy tắc xét mọi đoạn blend có giao. [Hai tham chiếu của w=0](PRECISION_AND_EXPORT.md) · [Kế hoạch thống kê](STATS_PLAN.md)

- C3-v34-031/032 tại 524682e766 đã giao toàn bộ đường E3 trên 32 nguồn, hiệu so với S và các guard FOCUS. P1, báo cáo và G1 đã cập nhật. Ở w=1, phép ghép blend đủ lưới trên 4/32 nguồn, 4/28 nguồn FOCUS. [Hiệu ghép theo nguồn của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar32-r1/e3_paired.csv)

- C1-100/102/103 đã hoàn tất. C3-v34-033/034/035 giao FAD với hai mốc, K4 scalar và phép kiểm CLAP cùng model. Bản thảo có các điểm E3 ở Bảng 2, FAD ở Bảng Q, cùng hai guard KL/xband. C2-111 giao kết quả waveform và chuẩn bị các biến thể vòng hai. [K4 scalar](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-scalar-k4-r1/scalar_k4.csv) · [K4 FAD](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-fad-k4-r1/fad_k4.csv)

## IN PROGRESS

- C3 giao E0 theo mask FOCUS/vocal (đơn lỗi không hidden clipping, hợp panel nguồn vocal), gồm PQ, SD/covariance, matched-PQ, type NI và cỡ mẫu. C3-v34-012 đã giao đủ bốn biên theo loại; C3-v34-017 cho joint power một phần 17,89–29,35% ở n=256 dựa trên bốn nguồn oracle. C1 đã ghi biên chất lượng và điều kiện ITERATE. Cần E0 thực dụng để cố định n, hiệu chuẩn matched-PQ và viết SHA luật; trong lúc này G1 DRAFT, gate count 0.
- Cập nhật P1 khi C3 giao PQ của các nội điểm blend trên toàn DEV_FIT32, cùng DFT0, IAD-S và shuffle. Hiện có đường E3 trên 32 nguồn, hiệu ghép với blend trên bốn nguồn và pilot E2 oracle riêng.
- C3 đã giao PQ và fast của E3, còn chấm IAD-shuffle, blend và ViSQOL. IAD-S đã giao đủ cho C3. Công cụ tạo P1 đọc e3_paired.csv cùng thư mục với arm_summary.csv. Khi C3 giao, hiển thị hiệu E3 trừ blend và IAD-S ở PQ khớp, độ phủ nguồn/cặp, số lượt thiếu giao và CI95 có điều kiện. DFT0 dùng phép so trực tiếp. DFT0, D3, vocal ba separator và EXT còn tiếp tục theo lane sở hữu. GATE_LOG 0.
- Bản sửa duy nhất của AT1 và AT4 đã được đối chiếu. Theo dõi outbox và ghi các yêu cầu quá 24 giờ khi có.

## NOT STARTED

- G1, CONFIRM, EXT chấm hệ đã freeze và OFFICIAL. Chỉ G1 KILL mới mở D2. MUSHRA ở P3 và F8 có chữ ký trước OFFICIAL.
