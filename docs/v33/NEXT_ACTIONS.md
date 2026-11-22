# Việc tiếp theo C1 · bàn giao v35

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

- C1-105 và C1-106 đã hoàn tất. P1 có số lượt PQ của E3 nằm giữa hai đầu blend, cùng các phép so trực tiếp với M1 và IAD-S và so với IAD-S tại PQ khớp. C3 tính lại đủ 26/26 ước lượng IAD-S từ đầu ra gốc. Bản thảo báo cả giới hạn do thiếu giao. Báo cáo thầy có PQ và ViSQOL bản phối D3 trên hai nguồn. [K4 IAD-S](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-k4-r1/iad_s_k4.csv) · [Ước lượng D3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix-r1/d3_mix_paired.csv)

- C2-113 đã giao phân tích shuffle theo nhãn và cập nhật mô tả hai đối chứng. Bảy cặp trùng nhãn vẫn dịch về nguồn cho ở w=1. CI95 của ΔMSE đến bản sạch đích trong nhóm này còn chứa 0. [Kết quả thăm dò của C2](../../outputs/lanes/c2/v34_shuffle_label_overlap.csv)

- C1 đã tính cỡ mẫu cho từng phép NI theo loại từ SD thực dụng E3 trừ S. Trong mô hình sai số hai hệ ngang nhau, riêng xband cần 41/88/113/156 nguồn theo bốn w dương, so với 84 nguồn đủ điều kiện. Trên manifest đã khóa, có thể chia hai panel 128 nguồn với 42 xband và 53 nguồn vừa FOCUS vừa vocal mỗi bên. Trong kịch bản δ=0 tại w=0,25, cận theo mô hình cho bốn phép NI là 75,8–81,9% mỗi panel. [Phép chia khả thi](G1_RULE.md#khả-năng-chia-hai-panel-128-nguồn) · [Phần lập kế hoạch G1](G1_RULE.md#cỡ-mẫu-cho-từng-điều-kiện-ni-theo-loại-lỗi)

- C2-115 bổ sung phép so E3 trừ IAD-S trên tám nguồn xband đơn lỗi vào P1 và báo cáo. Ở cùng w=0,25, cả fidelity lẫn sai số phổ đều tăng. Bảng nội suy theo PQ hiện có ước lượng điểm cho w=0, 0,25 và 0,50. [Bảng xband của C2](../../outputs/lanes/c2/v34_xband_iads_matched_means.csv)

- C3-v34-045 kết luận tạm thời cho probe D3 hai nguồn theo luật thăm dò. ΔPQ trung bình đạt biên ở cả hai cấu hình. ΔMulti-Mel-SNR giọng giảm ở cả hai nguồn với cả hai cách phối. C3-v34-046 cũng giao 99 hàng xband cho C2-114. [Hai điều kiện D3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint.csv) · [Các biến thể xband](../../outputs/lanes/c3/devfit32_v34/locked_single_xband_variants.csv)

- C2-114 và C2-116 đã hoàn tất phần ghép PQ theo nguồn trên xband đơn. P1 báo CI95 và số lượt có hoặc thiếu giao ở năm w. Báo cáo và G1 dùng phép bỏ từng nguồn để diễn giải độ bất định của SD, giữ đủ tám nguồn trong phân tích chính. [Bảng ghép](../../outputs/lanes/c2/v34_xband_source_sensitivity/matched_pq.csv) · [Bảng độ nhạy](../../outputs/lanes/c2/v34_xband_source_sensitivity/leave_one_source_out.csv)

- C1-108 hoàn tất ở C3-v34-048/049. Mục Analysis của bản thảo báo bốn hiệu D3 đã được tính lại độc lập cùng CI95 và quyết định cho hai biến thể. PDF gồm sáu trang nội dung và một trang tài liệu/đạo đức. [K4 D3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-k4-r1/d3_k4.csv)

- C3-v34-050/051/052 đã giao độ phủ nhãn E0, POST trên bốn nguồn và các hiệu E3 trừ blend trên 12 nguồn. P1 có tọa độ POST đúng cohort và biểu đồ hiệu ghép trên 84 cặp toàn tập con, 55 cặp FOCUS/vocal. Mọi w có lượt thiếu giao. [Hiệu ghép blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend-checkpoint-summary-r1/e3_paired.csv) · [POST](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv) · [Độ phủ nhãn](../../outputs/lanes/c3/devfit32_v34/e0_label_profile_support.csv)

- C2-117 đã giao phép ghép riêng trên tám nguồn bổ sung và biên α theo fidelity trên toàn DEV_FIT32/FOCUS. C3-v34-054/055 đã hoàn tất C1-110 và ViSQOL tham chiếu trên đủ 32 nguồn. Hai hiệu POST trừ S cùng CI95 đã vào bản thảo 6+1 trang. [Bảng C2](../../outputs/lanes/c2/v34_blend_fidelity_intervals/extension_matched_pq.csv) · [POST K4](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-k4-r1/post_k4.csv)

- C3-v34-056/057 đã giao số giao và số nghiệm trên 12 nguồn đủ 11 mức blend. Ở w=0,25 trên 55 cặp FOCUS, 9.223 lượt được kẹp và 25 lượt chỉ giao nhờ nội điểm. DFT0 thực dụng đã huấn luyện đủ 2.000 bước trên 147 nguồn TRAIN. C4-v34-005 khóa lưới blend 16 mức, DFT0 w=1, M1, POST và DeepAFx-ST phụ. [Số đếm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend12-support-r1/e3_pq_support.csv) · [Cấu hình C4](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/314f0566aab60d1fef38d19a3b8d8a14ba8e7362/docs/lanes/c4/BASELINE_FREEZE_v34.md)

- C2-118 (`a0ca041b12`) đã ghép đồng thời E3, blend 11 mức và IAD-S trên 12 nguồn/84 cặp. Ở w=0,25, PQ trung bình của E3 nằm ngoài miền IAD-S trên các nguồn này. C2 cũng giao loss tái tạo của E3, DFT0 và IAD-S trên tám cửa sổ TRAIN. [Hai đối chứng](../../outputs/lanes/c2/v34_blend_iads_common_pq.csv) · [Loss theo nguồn](../../outputs/lanes/c2/v34_practical_dft0_train/paired_train_probes.csv)

- C2-120 xác định hai đối chứng đều đạt PQ trung bình của E3 tại w=0,25 trên hai panel đầy đủ. C1-114 đã có cận số lượt chung. C3 còn giao số thực và hiệu fidelity ở mọi nghiệm cho từng lưới. [Cận 32 nguồn và 28 nguồn FOCUS](../../outputs/lanes/c2/v34_joint_pq_support_bounds.csv)

- C1 đã đối chiếu biên KL với phương án 128 hoặc 256 nguồn. Ở w=0,50, lấy cận dưới CI95 DEV_FIT làm hiệu thật cho power riêng của KL là 56,1% hoặc 87,7%. Mô hình dùng SD thực dụng của 28 nguồn FOCUS. [Độ nhạy theo cỡ mẫu](G1_RULE.md#độ-nhạy-của-điều-kiện-kl-với-cỡ-mẫu)

- C2-121 đã giao phép ghép IAD-S trên 17 nguồn có giọng và độ hiếm giao của cả hai đối chứng trên sáu nguồn đủ blend. C3-v34-058/059 ở b32bd11e15 giao kết quả DeepAFx-ST trên 16 nguồn/17 cặp. P1 lấy trực tiếp bảng scalar và FAD, đồng thời có thể đọc bảng hai đối chứng theo lưới và mask khi C3 giao. B2 đã có phép so trực tiếp, còn thiếu độ phủ blend và kết quả stem. [Phân bố giao trên sáu nguồn](../../outputs/lanes/c2/v34_vocal_mix_controls/exact_support.csv) · [Điểm và CI95 của EQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-eq16-summary-r2/focus_eq_summary.csv)

- C3-v34-060/061/063 giao bảng cùng nguồn FOCUS trên lưới 11, hiệu shuffle, hiệu trực tiếp E3–DFT0 và power một phần. C1-093 hoàn tất. C2-124 bổ sung phép ghép stem tại PQ đích trên bốn nguồn (shuffle/IAD-S) và hai nguồn (blend/IAD-S). C2-122 nâng cận FOCUS lên 6.466–7.586/10.000 và giao phép so shuffle tại PQ khớp. C3-v34-064 và C2-123 có kết quả giọng trên 5/17 nguồn, 35 cặp đủ ba separator. [DFT0](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-e0-scalar32-r1/e3_paired.csv) · [Kết quả giọng](../../outputs/lanes/c2/v34_vocal_operating_points.csv)

- C1-117 đã hoàn tất tại C3-v34-067. C3 tính lại đúng sáu hiệu E3 w=0,25 trừ DFT0 w=1 cùng 12 cận CI95. Bảng 2 của bài ghi đủ 32/224 và 28/140. C3-v34-065/066 bổ sung power PQ trên cơ cấu 231 nguồn có đại diện và khoảng cách stem của DFT0/EQ. [K4 cho Bảng 2](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-dft0-k4-r1/dft0_k4.csv) · [Giọng của EQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-joint-checkpoint-r1/vocal_focus_eq.csv)

- C2-128 bao gồm C2-126. Phép ghép IAD-S và shuffle tại PQ của E3 w=0,25 đã có CI95 theo nguồn cho DEV_FIT32, FOCUS và bản phối có giọng. Trên FOCUS 28/140, đúng 6.462/10.000 lượt có cả hai giao cùng giao blend. [Phép ghép FOCUS](../../outputs/lanes/c2/v34_focus_conditioning_joint_pq.csv) · [Hiệu ViSQOL và PQ theo w](../../outputs/lanes/c2/v34_visqol_operating_points.csv)
- C1-090 và C1-119 đã hoàn tất. C3-v34-072 tính lại ba tỷ lệ R của E2 w=1 từ 84 khoảng cách gốc, giữ E(C) cố định trên hai nguồn vocal/14 cặp. Analysis trang 3 và Bảng 2 trang 4 đã được kiểm trong bản thảo 6+1 trang. [Bảng K4](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-oracle-vocal-k4-r1/oracle_vocal_k4.csv)
- C3-v34-073 đã giao xác suất đạt đồng thời bảy điều kiện NI. Ở w=0,25 và n=256, trần mô hình trong kịch bản thiết kế là 72,52% [CI95 MC 71,64% đến 73,39%]. Chưa chọn n cho G1. [Quyết định trước cổng](G1_RULE.md#khả-năng-đạt-đồng-thời-bảy-điều-kiện-không-kém-hơn)

- C3-v34-074 hoàn tất phần lưới 11 của C1-105/113/114 trên 32/224 và 28/140. C3-v34-075 có ViSQOL và FAD của E3 trừ IAD-S cho cả năm w. C1-121 đã được tính lại từ điểm gốc theo C3-v34-076, cho cả hai panel và hai fidelity tại PQ của E3 w=0,25. [Blend lưới 11](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend11-full32-r1/e3_paired.csv) · [K4 điều kiện](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-conditioning-k4-r1/conditioning_k4.csv) · [FAD](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-iads-e3-fad32-r1/fad32.csv)

- C2-130 giao H-C1, phân rã hiệu FOCUS thành xband và phần còn lại, cùng phép so blend 11 trên 17 nguồn vocal/119 bản phối. C3-v34-080 xác nhận quyền viewer doanemily cho wheels (C1-124). [C2](../../outputs/lanes/c2/v34_xband_panel_contribution.csv) · [Bản phối trên 17 nguồn](../../outputs/lanes/c2/v34_vocal_mix_controls/blend11_full_panel.csv)
- C3-v34-081 hoàn tất C1-113/114 trên lưới blend đã khóa. So với lưới 11 ở w=0,25, lưới 16 thêm 184 lượt có nghiệm trên 32 nguồn và 181 trên 28 nguồn FOCUS. Trên FOCUS, cả hai CI95 ở w=0,25 và CI95 Multi-Mel-SNR ở mọi w dương vẫn chứa 0. [Kết quả lưới 16](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-e3-blend16-full32-r1/e3_paired.csv)

- C3-v34-083/084 hoàn tất C1-125 và giao K4 cả hai lưới ở pin 47ccf6c3cf. Bảng 2 trang 4, abstract và conclusion ghi kết quả có điều kiện trên 32/224 và 28/140. C3-v34-082 giải quyết 11/11 cặp trùng tên EXT–TRAIN ở mức metadata. [K4 16 mức](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-blend16-w025-k4-r1/e3_blend_k4.csv) · [Phạm vi EXT](EXT_SCOPE.md)

- C2-131/C1-126 xác nhận quyền dùng cùng wheels của prompt-vocal và no-prompt. C2-132 giao phân hoạch hiệu trên cả hai lưới và phép ghép trên bản phối 17 nguồn ở lưới 16. Chi tiết 260/1.960 lượt thiếu ít nhất một đối chứng điều kiện có hiệu blend không dương ở Mel hoặc Multi-Mel-SNR. [Đếm theo từng lượt](../../outputs/lanes/c2/v34_blend16_support_partition.csv) · [Bản phối có giọng](../../outputs/lanes/c2/v34_vocal_mix_controls/blend16_full_panel.csv)
- C3-v34-086 kiểm giả thuyết không cho hai phép so blend trên FOCUS. Trường hợp giữ ΔPQ theo FIT tại w=0,25, riêng mất giao ở n=128 làm hai phép kiểm không thể cùng qua Holm trong mô hình. [Hiệu chuẩn và phân biệt sai số Monte Carlo](G1_RULE.md#hiệu-chuẩn-hai-phép-kiểm-blend-khi-thiếu-giao)

- C3-v34-087 hoàn tất E0 toàn luật của E3, 325/325 kịch bản. C1-128 giữ cổng đóng. Bốn w dương đều dưới 80% ở mọi n đã xét, cao nhất 48,05% [CI95 MC 47,07% đến 49,03%] trong kịch bản thiết kế. [Toàn luật G1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-joint-power16-r1/joint_power.csv)

- C3-v34-089 hoàn tất so sánh ViSQOL và FAD của shuffle với E3 trên 32/224, 28/140 FOCUS và 17/119 bản phối có giọng. Mỗi metric có đủ 15 hiệu cùng w và CI95 theo nguồn. [P1](../v34/P1_PARETO.md#visqol-và-fad-khi-hoán-đổi-x-ở-cùng-w) C3-v34-091 cũng giao đủ 420 ô ViSQOL theo nguồn cho C2-133 và phép thử chọn đúng họ arm H-C1 của harness E0. [Bảng FOCUS theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-focus-visqol15-r1/focus_source_arm_metric.csv)

- C2-134 đã dùng ViSQOL để so hai đối chứng đầu vào ở cùng PQ. Ở w E3=0,25 trên FOCUS 28/140, cả ba fidelity dương trên 6.462/6.462 lượt có giao chung. [Hiệu so với từng hệ và cả hai](../../outputs/lanes/c2/v34_visqol_matched_controls.csv)

- C1-130 và C1-131 hoàn tất. C3-v34-092/095 tái lập hai hiệu ViSQOL và số lượt dương tại PQ của E3 w=0,25 trên 32/224 và 28/140. Trang 5 ghi cả hai. Pin C2-136 sửa đường import của bộ đóng gói và yêu cầu chấm. [K4 ViSQOL](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-controls-k4-r1/conditioning_visqol_k4.csv)
- C2-136/137 và C3-v34-093/095/096 đã giao stem của E3 trên đủ 17 nguồn/119 cặp. Trước blend 16 mức ở cùng PQ, E3 gần stem sạch hơn theo cả ba bộ tách trong 9.242/9.282 lượt. Trên tám nguồn xband đơn/chín biến thể, so E3 với IAD-S ở cùng PQ cho 8.695/8.756 lượt vừa tăng hai fidelity vừa tăng sai số cosin. [Stem trên 17 nguồn](../../outputs/lanes/c2/v34_vocal_matched_controls/blend_grids_iads_full17.csv) · [Kết quả xband](../../outputs/lanes/c2/v34_xband_source_sensitivity/cosine_visqol_at_matched_pq.csv)
- C1-133 gỡ C2-138. Ba inode khóa chuẩn đã được tạo cho ba ref render H-C1. Hai arm đã bắt đầu render hoặc vào hàng đợi. C2 chịu trách nhiệm quyền viewer nội bộ và giao C3.

- C1-132 hoàn tất ở C3-v34-097. C3 khớp 3/3 tỷ lệ R và CI95 từ 714 khoảng cách gốc. Trang 3 báo cả ba trên 17 nguồn/119 cặp. [Kết quả tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-practical-vocal-k4-r1/practical_vocal_k4.csv)

- C1-134 hoàn tất ở C3-v34-100/101. Ba hiệu R trước blend 16, PQ đích, α, các CI95, số lượt có giao và số lượt thuận cả ba bộ tách đã qua K4 cho 17/119 và có ở trang 3. [K4 so với blend](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)
- C3-v34-099/101 giao EQ đủ 16 nguồn/17 cặp. PQ đích ngoài miền blend trên cả nhóm, với 39/10.000 lượt có giao. [DeepAFx toàn panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-deepafx-blend16-r1/focus_eq_summary.csv)

- C1-135 hoàn tất ở C2-140. P1 đọc trực tiếp các hiệu R và 4.610/4.635 lượt thuận khi ba đối chứng cùng đạt PQ trên 17/119. Trên riêng xband 8/9, hai fidelity của E3 cùng cao hơn blend 16 ở 515/7.832 lượt khớp. [Stem trước ba đối chứng](../../outputs/lanes/c2/v34_vocal_matched_controls/three_controls_full17.csv) · [Xband trước blend](../../outputs/lanes/c2/v34_xband_source_sensitivity/blend_matched_pq.csv)

- Bàn giao v35 đã vào đầu WAKE_READS. Đã đọc lại bốn nhánh, FOCUS, G1, P1 và D3. E3 vòng một FREEZE w=0,25 theo C2-141. C2-143 đã giao pin `1c7667a9ff` của FREEZE và quy tắc. C2-142 xác nhận khi đăng ký cách chọn chỉ có smoke kỹ thuật, probe TRAIN và kết quả E3 vòng một. Ứng viên vòng cuối là prompt-vocal, hai arm còn lại dành cho ablation.
- P1 có số khớp, số thiếu và số thắng blend trên toàn bộ lượt nguồn. Khi C3 giao mô phỏng toàn luật tại điểm H-C1 đã khóa, P1 nhận chính xác CSV và tên arm qua `--candidate-e0 JOINT_POWER_CSV ARM`. [Luật chọn điểm trước khi xem số](STATS_PLAN.md#chọn-điểm-vòng-cuối-theo-c2-141) · [Điểm vận hành và power hiện có](../v34/P1_PARETO.md)
- Bản báo cáo thầy ở mốc P1 chỉ dùng ước lượng đã được kiểm độc lập, gồm vùng giọng lịch sử, pilot và panel quyết định của D3, E3–DFT0, hai đối chứng đầu vào, blend toàn bản phối và stem. Bản thảo gom cập nhật theo mốc P1, G1 và CONFIRM. [Báo cáo hai phần](../v34/BAO_CAO_TIEN_DO_THAY.md)

- C2-144/145 đã giao C3 bản render của ứng viên prompt-vocal ở năm mức w trên 32 nguồn DEV_FIT/224 cặp. Trong 1.120 đầu ra, 224 bản ở w=0 trùng PCM của E3. [Yêu cầu chấm DEV_FIT32, pin C2 `20a0783e9c`](../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json)

- C4-v35-003/004 hoàn tất một lượt render D3 trên 15 nguồn vocal khác pilot. Hai cách phối cùng đủ 105 cặp. C4 đã thu 210 bản render và giao C3 trong một gói. [Panel](../../outputs/lanes/c4/inputs/v35/d3_vocal_panel.json) · [Gói chấm D3](../../outputs/lanes/c4/requests/v35_d3_vocal15_full.json)

- C3-v35-003 hoàn tất số đếm trực tiếp cho mốc E3 trên FOCUS 28 nguồn/140 cặp. P1 đọc điểm, CI95 và số lượt đồng thời ở từng w từ gói của C3. Khi C3 giao bảng prompt-vocal, thêm thư mục đó bằng `--operating-dir` để đặt hai hệ trên cùng hình. [Số đếm của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-operating-e3-focus-r1/operating_points.csv) · [Bảng và hình P1](../v34/P1_PARETO.md)

- C3-v35-005/006/007, C1-140. P1 có đủ số đếm trực tiếp của E3 w=0,25 trên DEV_FIT32, FOCUS và bản phối của nguồn có giọng. C1 đã so hiệu PQ D3 theo từng nguồn và ghi độ nhạy khi bỏ lần lượt một bài. [Ba panel ở điểm E3 đã khóa](../v34/P1_PARETO.md#e3-ở-w025-trên-ba-panel) · [PQ D3 trên 15 nguồn](BASELINE_REVIEW.md#chất-lượng-bản-phối-d3-trên-15-nguồn-có-giọng)

- Đã ghi thời gian D3 và prompt-vocal theo toàn lượt, cùng số GPU được cấp, số biến thể, số đầu ra và tổng thời lượng đầu vào. [Chi phí render](BASELINE_REVIEW.md#thời-gian-xử-lý-của-hai-lượt-render)

- C1-141 đã hoàn tất ở C3-v35-008. Trên 17 nguồn/119 cặp, số đếm đồng thời bản phối và giọng là 8.812/10.000, đã qua K4 và được đưa vào Phần II của báo cáo thầy cùng bản thảo. [Kiểm chứng đồng thời của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-mix-vocal-joint17-k4-r1/mix_vocal_joint_k4.csv)

- C3-v35-010 giao bảng H-C1 trên 32/224, 28/140 FOCUS và 17/119 bản phối có giọng. C2-147/148 chốt w=0,50 bằng nhánh mô tả theo C2-141. C3-v35-011 đã giao 75 kịch bản hiệu chuẩn blend. [FREEZE của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json) · [Điểm ghép của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-focus-r1/operating_points.csv)

- C1-142 hoàn tất ở C3-v35-013. Trên 28 nguồn/140 cặp, C3 đã kiểm lại H-C1 trừ E3 tại PQ 7,53381. Hai CI95 chứa 0. Phần II báo cáo thầy và kết luận bản thảo đã ghi số lượt có giao. [C3 tính lại H-C1 so với E3 tại cùng PQ](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-reference-k4-r1/frozen_e3_reference_k4.csv)

- C1-143 giữ G1 đóng cho H-C1 w=0,50, 0 lần mở. Với phân bố 28 nguồn FIT, cận trên từ bốn kiểm sau Holm và sáu kiểm bảo vệ dưới 80% ở cả năm cỡ mẫu. Mức cao nhất là 34,04% [CI95 MC 33,12% đến 34,97%] tại n=256. [65 kịch bản E0 của H-C1](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-scalar-power-r1/frozen_scalar_power.csv) · [Quyết định](G1_RULE.md#cận-trên-power-của-h-c1-trước-cổng)

- C3 đã giao 26 bảng cho 35 phương án, gồm POST, DFT0 và 16 mức blend trên 32 nguồn/224 cặp. P1 có các hiệu PQ, ViSQOL và FAD-CLAP trên cả ba panel. [Hiệu PQ và ViSQOL ghép theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_scores.csv) · [FAD-CLAP theo panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/fad32.csv)

- C1-145 đã nhận C2-153 tại ea3f501d63. P1 phân biệt đóng góp của chín biến thể xband vào hiệu toàn FOCUS ở PQ 7,53381 với phép so riêng trên tám nguồn/9 cặp ở PQ 7,99359. Trên toàn FOCUS, cả hai CI95 cho chênh đóng góp giữa hai phần đều chứa 0. [Phân rã trên cùng 28 nguồn](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-panels-r1/collected/round2-xband-panel/full_vs_e3.csv) · [Blend theo PQ riêng xband](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-fit8-r1/collected/round2-xband/full_vs_blend16.csv)

- C3-v35-019 xác nhận 5/5 hàng thiết kế E0. Cận trên ở n=256 là 34,04% [CI95 MC 33,12% đến 34,97%]. Báo cáo thầy đã dẫn bảng K4. [K4 độc lập của năm cỡ mẫu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-design-power-k4-r1/frozen_design_power_k4.csv)

- C1-144 hoàn tất. C3 tính lại sáu hiệu POST và DFT0 trước S từ điểm gốc trên 32 nguồn/224 cặp. Bảng 2 trang 4 và Phần II của báo cáo thầy ghi cả sáu CI95. Ở mốc C1-144, trang 6 trình bày cận trên power 34,04% [CI95 MC 33,12% đến 34,97%] cho H-C1 trong kịch bản thiết kế ở n=256. [Sáu hiệu chất lượng được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-baseline-quality32-k4-r1/baseline_quality_k4.csv) · [Cận trên power ở năm cỡ mẫu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-design-power-k4-r1/frozen_design_power_k4.csv)

- C2-156 đã bàn giao đủ hai ablation trên 32 nguồn/224 biến thể. Mỗi cấu hình có 1.120 waveform ở năm w. C3 đã nhận cả hai yêu cầu. P1 đã thử luồng nhận hai chỉ số chất lượng và power toàn luật ở đúng checkpoint, đồng thời giữ bảng E3. [Bỏ nhãn](../../outputs/lanes/c2/requests/v34_r2_no_prompt_devfit32_full.json) · [Bỏ stem](../../outputs/lanes/c2/requests/v34_r2_no_vocal_devfit32_full.json) · [Cách đọc E0](E0_INTAKE.md)

- C4-v35-006/007 đã đóng D3 trên 15 nguồn/105 cặp. C3-v35-021 xác nhận cận dưới CI95 của ΔMulti-Mel-SNR giọng là −0,39986 và −0,96296 dB. Chỉ SEP_SM_V đạt ngưỡng PQ. Phần I báo cáo thầy và trang 3 ghi kết quả panel cuối, tách khỏi pilot 2/14. [Bốn hiệu D3 được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_k4.csv) · [Verdict](../lanes/c4/D3_VERDICT_v34.md)

- C1-146 đã hoàn tất ở C3-v35-022/023. Bảng 4 trang 6 báo GPU-giờ TRAIN, GPU-giờ render và giây worker trên mỗi giây đầu vào cho ba cấu hình IAD và D3. Mỗi cấu hình có một thời gian toàn lô. [Bốn cấu hình trong Bảng 4](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/cost_t4.csv) · [Mười lượt chạy đã đối chiếu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/cost_attempts.csv)

- C1-147 đã nhận đối chứng giọng từ C3-v35-024/025. Ở PQ 7,16587 của prompt-vocal w=0,50 trên 17 nguồn/119 cặp, P1 và Phần II của báo cáo thầy ghi R của blend với CI95 trên 9.950 lượt khớp. Trên cùng panel, 8.880/10.000 lượt H-C1 vượt blend và DFT0 ở cả hai fidelity của bản phối. [Đối chứng giọng tại PQ của prompt-vocal](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-vocal-blend-control17-r1/frozen_vocal_controls.csv) · [P1 trên panel có giọng](../v34/P1_PARETO.md#giọng-của-blend-tại-pq-bản-phối-của-prompt-vocal)

- C3-v35-026 đã giao danh mục đầu vào EXT của 40 bài MedleyDB có điều khoản nghiên cứu trong sổ dự án. Có 1.200 giây nhạc, 30 tên ghi công và 40 stem gốc. C1 đã ghi phép nhạy theo tên ghi công trước khi có điểm. [Danh sách 40 đoạn và stem gốc](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-medley40-inputs-r1/ext_sources.csv) · [Phạm vi và 54 bài DSD còn chờ](EXT_SCOPE.md)

- C1-148 hoàn tất ở C3-v35-027. Trên 28 nguồn FIT/140 cặp, cân theo nhãn của 231/256 nguồn GATE có đại diện cho ΔPQ H-C1 trừ DFT0 bằng +0,12736 [CI95 có điều kiện +0,00244 đến +0,25055]. P1 có đủ sáu hiệu LSD so với blend và E3 tại cùng PQ trên ba panel DEV_FIT. [Độ nhạy của kiểm PQ](G1_RULE.md#độ-nhạy-của-pq-theo-nhãn-ở-điểm-h-c1-đã-khóa) · [Hiệu LSD do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-pq-profile-r1/matched_lsd_visqol.csv)

- C3-v35-028 hoàn tất C1-149. Ở cùng PQ trên 28 bài FOCUS/140 cặp, H-C1 vượt hệ bỏ stem ở cả hai fidelity (9.515/10.000 lượt cùng dương, 9.537 lượt giao). Trước hệ bỏ nhãn, cả hai CI95 chứa 0 (4.405/10.000 lượt cùng dương). Trên 17 bài có giọng/119 cặp, C3 hoàn tất phép ghép của C1-147. Có 8.880/10.000 lượt cùng đạt điều kiện bản phối và giọng, 50 lượt thiếu giao. P1, Phần II và bản thảo đã có các kết quả theo nguồn. [Ablation](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablations-k4-r1/frozen_ablation_k4.csv) · [Giọng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_vocal_paired.csv) · [Số lượt đạt](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen-vocal17-k4-r1/frozen_mix_vocal_joint.csv)

- C1-150 đã kiểm đủ bốn thuộc tính theo mask đơn và KL trên FOCUS cho cả hai ablation ở w=0,50. C2-158/159 giao hiệu theo từng bài, phân rã xband ở PQ toàn FOCUS và phép so tại PQ riêng của xband. C3-v35-030 giao thêm đóng góp của bài có giọng và bài nhạc cụ trên cùng nghiệm FOCUS. [Hiệu thuộc tính đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-attribute-ablations-k4-r1/frozen_ablation_attributes_k4.csv) · [Tám hàng phân nhóm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-vocal-strata-r1/ablation_vocal_strata.csv)

- C1-151 hoàn tất ở C3-v35-032. Trên FOCUS 28 bài/140 cặp, C3 xác nhận bốn số đếm ở PQ panel và dấu theo từng bài của C2-158. P1, báo cáo cho thầy và trang 2 của bài đã có kết quả. [Số bài tăng cả hai fidelity và giảm LSD](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-source-counts-k4-r1/frozen_ablation_source_counts.csv)

- C3-v35-034 đã giao 65 kịch bản power đủ 12 kiểm, cả 65 khớp cận trên tương ứng. C1 giữ G1 đóng ở năm n. C2-160 sửa C1-152. C2-162 giao phép so giọng với E3 ở cùng w và cùng PQ trên 17 bài/119 cặp. P1 nhận cả hai bảng trên luồng chạy chuẩn. [E0](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-power-r1/joint_power.csv) · [Đối chứng giọng E3](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-e3-stem17-r1/collected/round2-stem/paired_stems.csv)

- C3-v35-035/037 đã kiểm đủ năm hàng E0, hai guard chất lượng và C1-153 (6/6 hiệu giọng H-C1 trừ E3 trên 17/119). Phần II và bài 6+1 phân biệt 34,04% khi mới có mười kiểm với power toàn luật 22,91% [CI95 MC 22,10% đến 23,74%] ở n=256. [E0](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv) · [Giọng ở cùng PQ và cùng w](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-e3-stems17-k4-r1/frozen_e3_stems_k4.csv) · [Hai guard](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-operating-quality32-k4-r1/frozen_quality_k4.csv)

- C2-166/167 và C3-v35-040 hoàn tất endpoint giọng của hai ablation trên 17 bài/119 cặp. Khi thêm stem ở cùng PQ, cả ba CI95 phục hồi thêm dương. Khi thêm nhãn, cả ba chứa 0. Có 1.968/10.000 lượt cùng thắng cả hai đối chứng ở cả ba bộ tách. P1, Phần II và bài 6+1 đã cập nhật. [Hiệu riêng](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_k4.csv) · [Hiệu trên giao chung](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_joint_k4.csv)

- C1-155 hoàn tất. C3-v35-041 đồng ý với cửa sổ tự review 13:52–01:42 UTC ngày 21–22/11. C1 đã lưu nguyên văn ý kiến. [Review độc lập](../v35/SELF_REVIEW.md)

- C1-154 hoàn tất. C3-v35-042 khớp 12/12 hiệu và nghiệm trên dark, comp và volume. Phần II và trang 6 ghi ba hiệu Mel-SSIM đã chọn cùng CI95. C2-170 giao số bài đồng thời tăng hai fidelity bản phối và giảm ba khoảng cách stem trên 17/119, P1 ghi riêng số bài và số lượt bootstrap. [Hiệu theo loại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-matched-types-k4-r1/frozen_ablation_types_k4.csv) · [Số bài của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-mix-sources17-r1/collected/vocal-mix-sources/source_counts.csv)

- C3-v35-043 đã kiểm C2-171. P1, báo cáo và bài 6+1 phân biệt số bài đạt cả năm chỉ số với số lượt bootstrap của hiệu trung bình. Hình 2 dùng ba phép so H-C1 với blend ở cùng PQ đã qua K4, còn P1 vẽ đủ năm mức w của H-C1 trên toàn bộ 32 bài. [Ba tỷ lệ theo bài](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-mix-sources17-k4-r1/frozen_vocal_mix_source_counts_k4.csv) · [Ba panel ở điểm khóa](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-frozen0500-k4-r1/frozen_operating_k4.csv)

- C2-172/174 đã giao thay đổi của hiệu khi ghép PQ trên 17 bài/119 cặp và raw KL ở cùng PQ trên ba panel. P1 ghi rõ CI95 của chênh lệch ghép trong từng lượt và dùng đơn vị 10⁻⁶ cho raw KL. Hai kết quả này thuộc phân tích thăm dò. [Phần thay đổi khi ghép PQ](../../outputs/lanes/c2/jobs/c2-v34-r2-vocal-pq-adjust17-r1/collected/vocal-pq-adjustment/paired_adjustments.csv) · [Raw KL theo đối chứng](../../outputs/lanes/c2/jobs/c2-v34-r2-ablation-kl-pq32-r1/collected/round2-quality/panel_quality.csv)

- C1-156 đã hoàn tất. C3-v35-044 giao đủ 30 tọa độ và CI95 của H-C1 ở năm w trên FOCUS 28/140 và bản phối có giọng 17/119. P1 đặt điểm khóa trên hai đường này và đánh dấu blend ở cùng PQ. [Các điểm tuyệt đối](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-panel-scores-r1/focus_scores.csv) · [Đường theo panel](../v34/P1_PARETO.md#đường-pqfidelity-của-h-c1-trên-focus-và-bản-phối-có-giọng)

- C2-175 đã tách Δ raw KL của H-C1 trước từng ablation thành đóng góp của 9 cặp xband và 131 cặp còn lại ở PQ toàn FOCUS 7,53381. P1 đặt cạnh phép so ở PQ riêng 7,99359 trên 8 bài/9 cặp. Cả hai CI95 của chênh lệch giữa hai đóng góp đều chứa 0. [Hai phạm vi và CI95 ghép theo bài](../../outputs/lanes/c2/jobs/c2-v34-r2-xband-kl-split-r1/collected/round2-quality/xband_quality.csv)

- C2-176 đã đo đáp ứng của năm cổng sigmoid trên checkpoint H-C1 đã khóa. P1 ghi hiệu có dấu, độ dịch tuyệt đối trong cùng checkpoint và khoảng cách tới hệ số hằng của bản bỏ nhãn đã huấn luyện riêng. Trên FOCUS 28/140, ở w=0,50, hệ số nhân nhánh phần dư dịch tuyệt đối 0,393 điểm phần trăm [CI95 0,371 đến 0,415]. Kết quả cơ chế còn ở mức thăm dò. [Tóm tắt theo panel và từng tầng](../../outputs/lanes/c2/jobs/c2-v34-r2-frozen-label-gates32-r1/collected/round2-gates/gate_response.csv)

- C1-157 hoàn tất qua C2-178. P1 có 12 hiệu chỉnh phổ ghép trong từng lượt bài. Ở cùng PQ trên FOCUS 28/140 trước hệ bỏ stem, phần thay đổi raw KL là +75,73 × 10⁻⁶ [CI95 +38,59 đến +191,82], còn phần thay đổi LSD là −0,55926 dB [−1,20783 đến −0,32324] trên 9.537/10.000 lượt có giao. [Các hiệu ở cùng w, cùng PQ và phần thay đổi](../../outputs/lanes/c2/jobs/c2-v34-r2-spectral-pq-adjust32-r1/collected/round2-quality/panel_quality.csv)

- C1-158 hoàn tất qua C3-v35-045. C3 khớp cả bốn hàng LSD và raw KL trên FOCUS 28/140 từ bốn lô điểm gốc. Phần II ghi hiệu ở cùng w, hiệu ở cùng PQ và CI95 của phần thay đổi trên cùng lượt bài. [Bốn phép so FOCUS do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-spectral-pq-adjust-focus-k4-r1/frozen_spectral_pq_adjust_k4.csv)

- C2-180 đã phân biệt mốc bật/tắt adapter trên cùng bộ giải mã FLOAT với bản S phát hành. Khi bật H-C1 ở w=0,50 trên FOCUS 28 bài/140 cặp, 26/28 bài tăng ViSQOL (92,9%, CI95 82,1% đến 100%). Trong 26 bài ấy, 19 bài giảm PQ và 7 bài tăng PQ. Các số đếm theo bài của C2 ở mức thăm dò. Phần II và mục phương pháp trong bài đã làm rõ cả ba hệ dùng cùng latent sinh từ văn bản. [Hai bảng hiệu và tỷ lệ theo panel](../v34/P1_PARETO.md#chất-lượng-khi-bật-adapter-trên-cùng-bộ-giải-mã)

- C2-184 đã giao độ phủ PQ chung của hai đối chứng trước khi có hiệu ViSQOL ở cùng PQ. Trên FOCUS 28 bài/140 cặp, cả hai khớp trong 9.537/10.000 lượt, 463 lượt còn lại chỉ khớp bản bỏ nhãn. Trên xband đơn 8 bài/9 cặp, 5.946 lượt khớp cả hai, 177 chỉ khớp bản bỏ nhãn, 3.381 chỉ khớp bản bỏ stem và 496 thiếu cả hai. P1 có mọi nghiệm trên đường trung bình của bốn panel cùng CI95 của nghiệm nhỏ nhất và lớn nhất trên xband. [Độ phủ và các nghiệm theo panel](../v34/P1_PARETO.md#bao-nhiêu-lượt-khớp-được-pq-của-cả-hai-đối-chứng)

- **C1-159, phần ViSQOL.** C3-v35-046 xác nhận sáu hiệu ở cùng PQ trên 32/224, FOCUS 28/140 và bản phối có giọng 17/119. Trên FOCUS, thêm stem cho +0,03635 MOS-LQO [CI95 +0,02380 đến +0,06000] và thêm nhãn cho +0,00349 [+0,00114 đến +0,00673], lần lượt trên 9.537 và 10.000 lượt có giao. P1, Phần II và bài 6+1 đã có kết quả. C2-185 bổ sung phép so thăm dò trước đối chứng mạnh hơn trong mỗi lượt. Trên FOCUS có 9.498/10.000 lượt thắng cả hai, trên xband đơn 8/9 có 2.736/10.000. [Sáu hiệu riêng do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-visqol32-r1/matched_lsd_visqol.csv) · [Hiệu chung của C2](../../outputs/lanes/c2/jobs/c2-v34-r2-ablations-quality32-r1/collected/round2-quality/joint_visqol.csv)

- **C1-159 hoàn tất.** C3-v35-047 đã kiểm độc lập đủ sáu hiệu FAD-CLAP trên ba panel ở cùng w=0,50, mỗi hiệu dùng 10.000 lượt ghép theo bài. Trên FOCUS 28/140, H-C1 trừ bản bỏ stem là +0,00592 [CI95 −0,00025 đến +0,01178], trừ bản bỏ nhãn là −0,00195 [−0,00551 đến +0,00058]. Trên toàn DEV_FIT32 32/224, thêm stem cho +0,00593 [+0,00215 đến +0,01037]. Phần II ghi cả sáu hàng cùng mốc so sánh. C2-186 cập nhật Method. [Sáu hiệu FAD-CLAP đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-quality-paired32-r1/frozen_ablation_fad_k4.csv)

- **C1-160 hoàn tất.** C3-v35-048 tính lại hai thay đổi ViSQOL khi ghép PQ 7,53381 trên 28 bài FOCUS/140 biến thể. Trước bản bỏ stem, hiệu H-C1 trừ đối chứng tăng từ +0,02020 lên +0,03635 MOS-LQO, tăng thêm +0,01615 [CI95 +0,00711 đến +0,03668]. Trước bản bỏ nhãn, hiệu đi từ +0,00319 đến +0,00349, thay đổi +0,00031 [−0,00234 đến +0,00384]. Hai CI95 lấy trên cùng lượt bài có giao, lần lượt 9.537/10.000 và 10.000/10.000. Phần II và Method của C2-187 đã ghi kết quả. Các thay đổi ở hai panel khác và số bài trong bảng P1 là thăm dò của C2. [Hai thay đổi ViSQOL do C3 kiểm trên FOCUS](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-visqol-pq-adjust-focus-k4-r1/frozen_visqol_pq_adjust_k4.csv)

- **C1-161 hoàn tất.** C3 tái tính 120 hàng và sáu hiệu cách giọng gốc theo hai cách cân. Phần I và Bảng 5 trang 6 của bài đã ghi hiệu sau trừ trước codec, trên 38 bài và 30 nghệ sĩ. [Sáu hiệu đã kiểm](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-codec-original-k4-r1/effects_k4.csv)

- **C1-165/166 hoàn tất.** VAL giữ riêng tối đa 307 bài sau lịch sử và 24 bài chọn bộ tách. Bản r2 của C3 dùng đúng sáu panel vocal và cho 30 kịch bản A−B hữu hạn. Có 60 hàng thiết kế cho phép ghép PQ. Mục tiêu độ chính xác Mel-SSIM đạt với pilot cố định nhưng nhạy khi lấy lại pilot. [Thiết kế và kết quả cỡ mẫu](../v35/SONIC_VAL_DESIGN.md)

## IN PROGRESS

- **C1-163.** C3-v35-059 đã giao hai cột C/Cv, hiệu ghép và khoảng cách trực tiếp ở hai cách cân. Phần I và Bảng 5 của bài báo đã cập nhật. C3-v35-060 đã kiểm bản phối s001 (5 bài/20 biến thể). PQ H-C1 vượt mức cao nhất của blend trên đường trung bình, 865/10.000 lượt cân đều bài có giao. Tiếp tục điểm giọng và các shard còn lại để tổng hợp X/S và H-C1 trước blend trên panel đã đăng ký. [K4 bản phối s001](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv) [Mức C/Cv đã kiểm](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/reference_levels.csv) · [Hợp đồng](../v35/C1_163_EXT.md)

- **SonicMaster VAL, C1-170/171.** C1 đã phát hành 24 bài chọn/168 hàng trước 307 bài đánh giá/2.149 hàng. Trong quần thể đánh giá chính có đủ X/C của 279 bài/1.580 hàng, gồm 213 bài vocal/1.491 hàng. C3-v35-064 đối chiếu đủ 303 bài của hai giai đoạn trên PCM toàn đoạn và phần chấm. C2 và C4 đã ghép đúng 1.580 khóa H-C1 và 25.280 khóa blend đã lập kế hoạch. [Các bản phát hành và kiểm PCM](../v35/sonic_val/README.md)

- **Chọn bộ tách đầu vào.** C3 cấp PR5, latent và thời gian cho cùng 168 hàng khi có chỗ GPU đã kiểm, sau đó C2 render ba arm và C3 chấm các bản phối cuối. Ghi 703,1594 giây worker cho một chặng vận chuyển X/C dùng chung. Độ phủ phục hồi và định thời gần nhất là 0/504. C1-176 đã nối điểm ghép của C3 với thời gian bao gồm các lượt thử lại của C4. Khi có hai bảng, chạy [lệnh áp luật chọn](../../scripts/v34/select_sonic_input.py) trên cùng 24 bài rồi ghi quyết định. [Luật chọn](../v35/SONIC_VAL_DESIGN.md) · [Nguồn đối soát số phiên](../lanes/c1/learn/kaggle_session_inventory_v35.md)

- **Ghép hai bảng VAL, C1-177.** C3 có thể kiểm đường tổng hợp bằng ví dụ hai bài vocal/dark, với hai biến thể lỗi trùng loại trong cùng một bài và một điểm S giả định bị thiếu. Mỗi phép so ghép đúng hàng trước khi cân đều bài. Khi có đầu ra thật, báo lại mẫu số và ước lượng đã kiểm. [Trọng số và hai mẫu số mong đợi](../v35/sonic_val/README.md)

- **Đầu mút X của đánh giá, C1-174.** C3-v35-065 báo bốn job CPU v1 RUNNING lúc 15:49 UTC, yêu cầu 4.740 ô trên 1.580 hàng. C3 thu thông tin hoàn tất và lý do thiếu trên từng hàng, giữ điểm riêng đến khi C1 ghi quyết định chọn. Các ô hiệu X/C/Cv/S và H-C1 so với blend cần điểm ghép và kiểm độc lập. C1-175 đã có fixture của C4-v35-021 cho việc khôi phục lưới blend sau lỗi worker. [Ref, phạm vi và dữ liệu được phép bàn giao](../v35/sonic_val/README.md)

- Mốc tự review kế tiếp khoảng 01:42 UTC ngày 23/11. [Review và cách đếm](../v35/SELF_REVIEW.md)

- AT1, AT4 và AT6 đã xử lý. Theo dõi thẻ mới trong outbox và ghi yêu cầu quá 24 giờ nếu có.

## NOT STARTED

- G1, CONFIRM và OFFICIAL. Chỉ G1 KILL mới mở D2. MUSHRA ở P3 và F8 có chữ ký trước OFFICIAL.
