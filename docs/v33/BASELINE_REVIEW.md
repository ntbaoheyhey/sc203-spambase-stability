# Baseline DEV_FIT: giữ kết quả bất lợi và cohort riêng

## Chất lượng bản phối D3 trên 15 nguồn có giọng

Trên 15 nguồn DEV_FIT/105 cặp, chỉ SEP_SM_V đạt ngưỡng trung bình ΔPQ ≥ −0,05 so với S. Cả hai cách phối đều có tám nguồn đạt mức này khi xem từng bài. Nhóm đã đăng ký quyết định theo trung bình cân đều nguồn. Mỗi nguồn đóng góp bảy biến thể. CI95 dưới đây lấy trực tiếp từ 10.000 lượt bootstrap ghép theo nguồn của C3-v35-005. [Điểm toàn panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix15-r1/d3_mix_paired.csv) · [Hai hiệu PQ trong mỗi bài](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix15-r1/d3_mix_sources.csv)

| Cách phối trừ S | Trung bình ΔPQ, 15 nguồn/105 cặp [CI95] | Số nguồn có ΔPQ ≥ −0,05 | Khoảng của 15 trung bình khi bỏ lần lượt một nguồn, 14 nguồn/98 cặp | Số lần trung bình ≥ −0,05 |
|---|---:|---:|---:|---:|
| SEP_SM | −0,05907 [−0,20245 đến +0,05894] | 8/15 | −0,09283 đến −0,00506 | 3/15 |
| SEP_SM_V | −0,02858 [−0,08429 đến +0,02615] | 8/15 | −0,04028 đến −0,01284 | 15/15 |

Phép xem độ nhạy được thực hiện sau khi có điểm PQ. Với mỗi bài, C1 lấy tổng của 15 hiệu PQ theo nguồn trừ hiệu của bài đó rồi chia cho 14. Hai đầu khoảng là giá trị nhỏ nhất và lớn nhất trong 15 phép tính. Quyết định D3 vẫn lấy đủ 15 nguồn đã khóa. [Mã dựng hình và tính độ nhạy](../../scripts/v34/plot_d3_pq.py)

Cùng một tín hiệu giọng phục hồi được ghép với hai phần nền. SEP_SM_V có PQ cao hơn SEP_SM ở 8/15 nguồn. Trên nguồn 2153555, ΔPQ trước S là −0,81510 cho SEP_SM và −0,15384 cho SEP_SM_V. Trên nguồn 1085262, thứ tự đảo lại với +0,41363 và +0,09970. Hình nối hai phép đo của cùng một nguồn. C4 đã áp cả hai điều kiện với điểm giọng đã kiểm của C3. [Phép phối](../../src/lanes/c4/baselines/v33_transforms.py) · [Điểm theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix15-r1/d3_mix_sources.csv)

![Hai hiệu PQ theo từng bài và CI95 của trung bình 15 nguồn](../v34/D3_PQ_15_SOURCES.png)

### Quyết định cuối D3 trên 15 nguồn

C4-v35-006/007 đã đóng D3. Trên 15 nguồn/105 cặp, SEP_SM trừ S đạt +0,09050 dB Multi-Mel-SNR giọng HTDemucs [CI95 −0,39986 đến +0,52712], SEP_SM_V đạt −0,17638 dB [−0,96296 đến +0,43253]. Hai cận dưới đều thấp hơn 0 dB. Chỉ SEP_SM_V đạt ngưỡng trung bình ΔPQ ≥ −0,05. C3-v35-021 kiểm lại bốn hiệu và 30 hàng theo nguồn. Quyết định này đóng phép thử tách rồi phục hồi. Quyết định G1 cho IAD thuộc cổng riêng và vẫn có 0 lần mở. [Bốn hiệu D3 được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_k4.csv) · [Hiệu ghép theo từng bài](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_joint_sources.csv) · [Luật của C4](../lanes/c4/D3_VERDICT_v34.md)

### Thời gian xử lý của hai lượt render

Lượt D3 hoàn tất hai cách phối trong 4.533,44 giây trên hai T4. Mỗi biến thể đầu vào dài 30 giây (1.323.000 mẫu ở 44,1 kHz). Một đoạn nhạc được tính một lần dù worker xuất nhiều bản phối hoặc nhiều mức w. Cột cuối lấy thời gian worker chia cho tổng thời lượng các biến thể đầu vào của chính lượt đó.

| Lượt render trên DEV_FIT | Nguồn / biến thể | Tổng giây đầu vào | Waveform xuất | Giây worker | GPU-giờ được cấp | Giây worker / giây đầu vào |
|---|---:|---:|---:|---:|---:|---:|
| D3, SEP_SM và SEP_SM_V chung lượt | 15 / 105 | 3.150 | 210 | 4.533,44 | 2,518576 | 1,4392 |
| Prompt-vocal, năm mức w chung lượt | 32 / 224 | 6.720 | 1.120 | 5.597,85 | 3,109919 | 0,8330 |

D3 dùng bản phối S đã có sẵn, tách giọng từ X và S rồi dùng chung phần giọng đã phục hồi cho hai cách phối. Worker chạy trên đoạn đầu vào đầy đủ và xuất 1.320.960 mẫu mỗi waveform cho bước chấm. Hai T4 phục vụ các nhóm nguồn song song. GPU-giờ bằng thời gian worker nhân hai rồi chia 3.600. [Đầu vào D3](../../scripts/lanes/c4/d3_panel_v35.py) · [Hai bước tách và phối](../../scripts/lanes/c4/v33_d3_worker.py) · [Thời gian worker D3](../../outputs/lanes/c4/jobs/c4-v35-d3-vocal15-r1/collected/c4-v35-d3/result.json)

Prompt-vocal xuất cả năm mức w trong tám nhóm nguồn trên hai T4. Các phép chấm của C3 có lượt chạy riêng. Mỗi hàng là một lần đo cho toàn bộ công việc ghi ở hàng đó. Chi phí tăng thêm của từng cách phối, độ trễ ở một mức w cố định và CI95 giữa các lần chạy còn thiếu số đo. [Thời gian worker prompt-vocal](../../outputs/lanes/c2/jobs/c2-v34-r2-prompt-vocal-fit32-r1/collected/iad-render-runtime/result.json) · [Các đoạn đầu vào](../../outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json) · [Các lần render của C2](../lanes/c2/METHOD_DRAFT_v33.md#chi-phí-render-trên-dev_fit32)

### Chi phí của ba cấu hình vòng hai

C2-156 đã giao cả ba lượt render, mỗi lượt có 1.120 waveform từ năm mức w trên cùng 32 bài DEV_FIT/224 biến thể. Mỗi cấu hình học 459.812 tham số trong 2.000 bước trên 147 bài TRAIN. Bảng tách chi phí huấn luyện khỏi chi phí xuất âm thanh. Hai T4 xử lý mỗi lượt render, với 6.720 giây âm thanh đầu vào duy nhất.

| Cấu hình | GPU-giờ TRAIN | Giây worker render | GPU-giờ render | Giây worker / giây đầu vào |
|---|---:|---:|---:|---:|
| Nhãn và stem (prompt-vocal) | 7,562305 | 5.597,85 | 3,109919 | 0,8330 |
| Bỏ nhãn (no-prompt) | 8,129610 | 5.369,99 | 2,983329 | 0,7991 |
| Bỏ stem (no-vocal) | 7,202626 | 5.308,74 | 2,949300 | 0,7900 |

No-prompt dùng 7,901735 GPU-giờ tới bước 1.978 và 0,227875 cho lần nối. Hai lượt khởi động prompt-vocal chưa được cấp GPU ghi nhận 0 GPU-giờ. Thời gian render bao gồm nạp dữ liệu và xuất tệp. Mỗi cấu hình có một lần đo toàn lô. Độ trễ ở một w cụ thể còn cần phép đo riêng. C1-146 hoàn tất. C3 đối chiếu mười lượt từ số đo worker và GPU được cấp, gồm cả các lượt cấp phát lỗi và lần nối. Bảng 4 của bản thảo ghi các số đo cho ba cấu hình cùng D3. [Bốn cấu hình trong Bảng 4](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/cost_t4.csv) · [Mười lượt chạy đã đối chiếu](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/cost_attempts.csv) · [Lịch sử TRAIN và render](../../outputs/lanes/c2/RUNS.csv) · [Worker bỏ nhãn](../../outputs/lanes/c2/jobs/c2-v34-r2-no-prompt-fit32-r1/collected/iad-render-runtime/result.json) · [Worker bỏ stem](../../outputs/lanes/c2/jobs/c2-v34-r2-no-vocal-fit32-r1/collected/iad-render-runtime/result.json)

## So POST và DFT0 với S trên toàn bộ DEV_FIT32

C3 đã giao 26 bảng cho 35 phương án trên 32 nguồn/224 cặp. POST có PQ cao hơn S, trong khi ViSQOL thấp hơn và FAD-CLAP cao hơn. DFT0 w=1 bất lợi so với S trên cả ba phép đo. Các CI95 lấy lại nguồn ghép cặp. FAD-CLAP thấp hơn ứng với phân bố embedding gần nhạc sạch hơn.

| Phương án trừ S, 32 nguồn / 224 cặp | ΔAudiobox PQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---:|
| POST | +0,02107 [+0,01165 đến +0,03276] | −0,15143 [−0,18335 đến −0,12049] | +0,16941 [+0,13096 đến +0,20603] |
| DFT0 w=1 | −0,10065 [−0,17731 đến −0,01723] | −0,12199 [−0,16731 đến −0,08125] | +0,29646 [+0,23107 đến +0,36808] |

P1 báo riêng kết quả trên FOCUS/vocal (28 nguồn/140 cặp) và trên bản phối có giọng (17/119). Hai panel này dùng lại nguồn trong DEV_FIT32. C1-144 hoàn tất. C3 tính lại từ PQ, ViSQOL và embedding gốc trên 32/224, khớp cả sáu hiệu và các cận CI95. [Sáu hiệu chất lượng được C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-baseline-quality32-k4-r1/baseline_quality_k4.csv) · [Hiệu PQ và ViSQOL ghép theo nguồn](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_scores.csv) · [FAD-CLAP theo panel](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/fad32.csv)

## POST và các baseline phát triển trước đó

POST tăng nhẹ điểm Audiobox PQ và giảm ViSQOL so với S trên bốn nguồn DEV_FIT ban đầu, 28 cặp. Mel-SSIM, LSD và KL cũng bất lợi. PQ tuyệt đối của POST là 7,38814 [CI95 6,45765 đến 8,15900], ViSQOL là 3,60673 [3,52080 đến 3,68778]. C3-v34-051 đã giao hai điểm và các hiệu cân đều theo nguồn. C3-v34-054 tính lại độc lập cả hai hiệu cùng CI95 từ điểm gốc. [K4 cho bản thảo](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-k4-r1/post_k4.csv) · [PQ và ViSQOL của C3](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-post4-complements-r1/post_summary.csv)

| Metric, POST − S | n nguồn / cặp | Delta [CI95] |
|---|---:|---|
| mel_ssim | 4 / 28 | -0.02665268 [-0.03321782; -0.01881347] |
| mmsnr | 4 / 28 | -0.2067321 [-0.4209877; 0.0193824] |
| lsd | 4 / 28 | 5.732565 [4.715449; 7.39682] |
| kl | 4 / 28 | 0.0002574524 [0.000102236; 0.0004126688] |
| Audiobox PQ | 4 / 28 | +0,01317 [+0,00137 đến +0,02424] |
| ViSQOL | 4 / 28 | −0,20421 [−0,27424 đến −0,12168] |

CI percentile theo nguồn, 10.000 draw/seed 20261120, pointwise và chỉ thăm dò. MMSNR CI cắt 0; không dùng bảng này để chọn baseline hoặc thay verdict gate. Giữ 320 bảng/604 dòng theo nguồn và 56 score bindings. Các bảng theo loại/nhóm/vocal giữ n/missingness; nhóm chồng lấn không tạo thêm quan sát độc lập.

Kết quả C3 pin `c1735e80fc69d4c74308a933b4131934afdfaf6b`, SHA `4cfc9b7a7014a49e316036c5932bbce61de8a742f514f0a3f73d70eba110ca5d`. [Receipt C1](../../outputs/v33/provenance/c3_post_summary_review_v33.json). C3-083 đã merge tại `e13cc9c9736822fb255baa57b610f8dde89d2e31`; các bản sao C4/C2 giữ nguyên số, lần lượt tích hợp tại `78dc204d333916fbe135e6b8ccbe2b58f8a8f10f` và `5959d6980cef1d3cb9b7d7006e0888dcc5043f16`.

BLEND/M1 cohort mới gồm 28 nguồn khác E2, 196 cặp và 2.352 waveform outputs; đã merge qua C4-104 tại `4224267178224a185547a56be66120d43dd39f8d`. Độ phủ metadata đủ 19 loại/5 nhóm, gồm 15 nguồn vocal/105 cặp và 13 nguồn instrumental/91 cặp. Các số này mô tả coverage, không phải metric quality hoặc chứng minh power. [Receipt C4 intake](../../outputs/v33/provenance/c4_devfit196_final_merge_intake_v33.json).

C3 sẽ ghép bảy shard fast vào summary riêng bằng trung bình đều nguồn và bootstrap cặp theo nguồn; không trung bình các shard means, không bootstrap 2.352 outputs như độc lập, không gộp với bốn nguồn E2 khi arm coverage chưa đồng nhất. Không thêm GPU reservation, chọn alpha hoặc tuyên bố Pareto từ continuation này.
