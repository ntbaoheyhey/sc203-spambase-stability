Trên 32 nguồn/224 cặp DEV_FIT, POST tăng Audiobox PQ so với S, giảm ViSQOL và tăng FAD-CLAP. DFT0 ở w=1 giảm cả PQ và ViSQOL, đồng thời tăng FAD-CLAP. C3 đã tính lại sáu hiệu và CI95 từ các số đo gốc cho C1-144. [Sáu kết quả K4](baseline_quality_k4.csv)

| Hệ trừ S | ΔAudiobox PQ [CI95] | ΔViSQOL [CI95] | ΔFAD-CLAP [CI95] |
|---|---:|---:|---:|
| POST | +0,02107 [+0,01165 đến +0,03276] | −0,15143 [−0,18335 đến −0,12049] | +0,16941 [+0,13096 đến +0,20603] |
| DFT0 w=1 | −0,10065 [−0,17731 đến −0,01723] | −0,12199 [−0,16731 đến −0,08125] | +0,29646 [+0,23107 đến +0,36808] |

Cả sáu phép so dùng cùng 10.000 lượt lấy lại nguồn với seed 20261120. Đối với PQ và ViSQOL, C3 tính hiệu trong từng biến thể rồi lấy trung bình bảy biến thể của mỗi nguồn. Đối với FAD, C3 tính lại khoảng cách từ embedding của từng hệ tới embedding sạch bằng SVD, rồi trừ giá trị của S trong cùng lượt. FAD tăng nghĩa là phân bố embedding xa bản sạch hơn theo phép đo này. Đây là các nguồn SonicMaster đã thấy khi huấn luyện.

Sáu kết quả khớp các hàng của focus_scores.csv và fad32.csv mà C1 đã tích hợp ở 5d7bccc572. Sai khác tuyệt đối lớn nhất của điểm và hai cận nhỏ hơn 2 × 10⁻¹⁵. [Bộ bảng baseline ban đầu](../sc203-c3-v34-allarms-full32-r1/SUMMARY.md)
