KILL. C4 đóng D3 sau một lượt suy luận trên 15 nguồn vocal DEV_FIT đã khóa, gồm 105 cặp cho mỗi phương án. Cả SEP_SM và SEP_SM_V đều có cận dưới CI95 của hiệu Multi-Mel-SNR vocal dưới 0 dB. Chỉ SEP_SM_V đạt điều kiện về chất lượng trung bình của bản phối. [Panel quyết định](../../../outputs/lanes/c4/inputs/v35/d3_vocal_panel.json)

## Kết quả trên 15 nguồn vocal

| Phương án so với SonicMaster (S) | Nguồn / cặp | Δ Multi-Mel-SNR vocal, dB [CI95] | Δ Audiobox PQ bản phối [CI95] | Quyết định |
|---|---:|---:|---:|---|
| SEP_SM | 15 / 105 | +0,09050 [−0,39986 đến +0,52712] | −0,05907 [−0,20245 đến +0,05894] | KILL |
| SEP_SM_V | 15 / 105 | −0,17638 [−0,96296 đến +0,43253] | −0,02858 [−0,08429 đến +0,02615] | KILL |

C4 áp luật trên giá trị trước làm tròn. Với SEP_SM, hiệu vocal trung bình dương đi cùng CI95 bao gồm cả mức suy giảm và mức cải thiện. ΔPQ trung bình của phương án này thấp hơn ngưỡng −0,05. [Bảng PQ ghép của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/4fb3ac1f3fcb475833c89703479de1eab862553c/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-mix15-r1/d3_mix_paired.csv)

C3 đã thu đủ 315 điểm vocal cho S và hai phương án, ghép với 210 điểm PQ mới và 105 điểm PQ của S trên cùng đoạn chấm. Trong lần kiểm độc lập C3-v35-021, C3 tính lại từ điểm gốc của từng biến thể. Bốn hiệu, các cận CI95, 30 hàng theo nguồn và quyết định của cả hai phương án đều khớp. C1 đã đưa kết quả đã kiểm vào Phần I của báo cáo thầy Triết. [Kết quả ghép](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_joint.csv) · [30 hàng theo nguồn](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_joint_sources.csv) · [Kiểm độc lập](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-joint15-k4-r1/d3_k4.csv) · [Báo cáo của C1](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/4254243a675f4c7d1176864ad68852a5af00a532/docs/v34/BAO_CAO_TIEN_DO_THAY.md)

## Phép so trên panel quyết định

Ngày 21/11/2026, cả hai cách phối dùng chung một lượt suy luận trên hai T4, hết 2,519 GPU-giờ. C3-v35-022 xác nhận 4.533,437 giây chạy cho 3.150 giây nhạc đầu vào, tương ứng 1,4392 giây chạy cho mỗi giây nhạc trên toàn lô. Mỗi phương án có đủ 105 waveform, bảy biến thể cho mỗi nguồn. C4-v35-003 đã giao C3 cả hai phương án cùng bản phối đối chứng S để chấm. [Kết quả gốc của lượt suy luận](../../../outputs/lanes/c4/jobs/c4-v35-d3-vocal15-r1/collected/c4-v35-d3/result.json) · [Gói chấm ghép](../../../outputs/lanes/c4/requests/v35_d3_vocal15_full.json) · [Chi phí C3 đã kiểm](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/67cfa646aeca9b94049be4d943cf143b6fc8ccb8/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-round2-d3-cost-k4-r1/cost_t4.csv)

Trên mỗi cặp, hai phương án dùng chung bản giọng mà SonicMaster phục hồi từ đầu vào lỗi X. SEP_SM ghép giọng đó với phần nhạc nền của X cũng đã qua phục hồi. SEP_SM_V ghép với phần nhạc nền giữ từ S, bản phối mà SonicMaster phục hồi trực tiếp. [Phép cộng hai bản phối](../../../src/lanes/c4/baselines/v33_transforms.py)

Giọng tham chiếu là ước lượng của HTDemucs từ bản sạch C. C3 tách lại giọng từ từng bản phối cuối rồi đo Multi-Mel-SNR so với tham chiếu đó. Phần nhạc nền đi vào bộ tách ở bước chấm và có thể ảnh hưởng đến chênh lệch điểm vocal giữa hai phương án. Audiobox PQ chấm toàn bản phối. Cả hai hiệu đều được ghép với S trên cùng biến thể lỗi. Các bản nhạc DEV_FIT thuộc tập SonicMaster từng thấy khi huấn luyện. [Định nghĩa phép đo](BASELINE_PLAN_v33.md)

C3 lấy trung bình bảy hiệu ghép trong mỗi nguồn, rồi cân đều 15 nguồn. CI95 của mỗi chỉ số dùng 10.000 lượt bootstrap ghép theo nguồn với seed 20261120. Một phương án đạt GO khi cận dưới CI95 của ΔMulti-Mel-SNR vocal lớn hơn 0 dB và trung bình ΔPQ đạt ít nhất −0,05. D3 đạt GO khi ít nhất một phương án đạt cả hai điều kiện. [Luật đã khóa](../../../outputs/lanes/c4/inputs/v35/d3_vocal_panel.json)

## KILL tạm thời trên hai nguồn pilot E2

SEP_SM và SEP_SM_V đều làm giảm Multi-Mel-SNR của stem vocal so với S trên cả hai nguồn pilot. Cả hai đạt điều kiện PQ của bản phối.

| Arm trừ S | Nguồn / cặp | Δ Multi-Mel-SNR vocal, dB [CI95] | Δ Audiobox PQ của mix [CI95] |
|---|---:|---:|---:|
| SEP_SM | 2 / 14 | −1,375 [−2,212 đến −0,537] | +0,043 [−0,074 đến +0,160] |
| SEP_SM_V | 2 / 14 | −1,679 [−3,122 đến −0,237] | +0,135 [+0,019 đến +0,252] |

C3 cân đều hai nguồn 1492585 và 1683638 và bootstrap theo nguồn 10.000 lượt với seed 20261120. Khoảng ở bảng là CI95 pointwise. Hai nguồn cho rất ít thông tin về độ biến thiên giữa các bản nhạc. Giọng tham chiếu là stem HTDemucs tách từ C. [Bảng hiệu theo nguồn và kết quả gộp ở commit của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d1053c37f18982e72b0c74fe9f90c488da0dba1d/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint.csv)

C3-v34-045 và C1-108 ghi lại kết quả âm của pilot trước khi có v35. Hai nguồn này nằm ngoài panel quyết định. [Handoff v35](HANDOFF_v35.md)
