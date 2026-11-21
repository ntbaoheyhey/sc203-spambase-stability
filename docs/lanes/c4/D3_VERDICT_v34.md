KILL tạm thời trên hai nguồn pilot. Handoff v35 yêu cầu một verdict cuối trên ít nhất mười nguồn vocal.

SEP_SM và SEP_SM_V đều làm giảm Multi-Mel-SNR của stem vocal so với S trên cả hai nguồn của probe. Cả hai đạt điều kiện PQ của bản phối. Luật đã khóa đòi hỏi đồng thời cận dưới CI95 của hiệu vocal lớn hơn 0 và trung bình ΔPQ ít nhất −0,05.

| Arm trừ S | Nguồn / cặp | Δ Multi-Mel-SNR vocal, dB [CI95] | Δ Audiobox PQ của mix [CI95] |
|---|---:|---:|---:|
| SEP_SM | 2 / 14 | −1,375 [−2,212 đến −0,537] | +0,043 [−0,074 đến +0,160] |
| SEP_SM_V | 2 / 14 | −1,679 [−3,122 đến −0,237] | +0,135 [+0,019 đến +0,252] |

C3 cân đều hai nguồn 1492585 và 1683638 và bootstrap theo nguồn 10.000 lượt với seed 20261120. Khoảng ở bảng là CI95 pointwise. Hai nguồn cho rất ít thông tin về độ biến thiên giữa các bản nhạc. Giọng tham chiếu là stem HTDemucs tách từ C. [Bảng hiệu theo nguồn và kết quả gộp ở commit của C3](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/d1053c37f18982e72b0c74fe9f90c488da0dba1d/outputs/lanes/c3/devfit32_v34/sc203-c3-v34-d3-vocal-r1/d3_joint.csv)

C3-v34-045 và C1-108 ghi lại kết quả âm của pilot trong báo cáo trước khi có v35. Panel quyết định dùng toàn bộ 15 nguồn vocal của cohort 28 nguồn mới, khác hai nguồn này. [Handoff v35](HANDOFF_v35.md) · [Panel đã khóa](../../../outputs/lanes/c4/inputs/v35/d3_vocal_panel.json)
