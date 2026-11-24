Ở cùng PQ bản phối của từng nhóm lỗi, thêm stem đầu vào khi giữ nhãn làm Mel-SSIM giảm trên dark và tăng trên volume. Trên volume, thêm nhãn khi giữ stem làm Mel-SSIM giảm. Trên comp, cả bốn CI95 chứa 0. Sáu CI95 của hiệu Multi-Mel-SNR đều chứa 0. [12 hiệu, mọi nghiệm w và độ phủ](ablation_matched_types.csv)

| Nhóm (bài/cặp) | PQ đích | Đối chứng của H-C1 w=0,50 | w của đối chứng cho Mel / SNR | ΔMel-SSIM [CI95] | ΔMulti-Mel-SNR, dB [CI95] | Có giao / 10.000 | Cả hai hiệu dương / 10.000 |
|---|---:|---|---|---:|---:|---:|---:|
| dark (8/8) | 7,92003 | Bỏ stem | 0,84856 / 0,84856 | −0,05253 [−0,06248 đến −0,00619] | −0,22856 [−0,53556 đến +0,00748] | 8.784 | 19 |
| dark (8/8) | 7,92003 | Bỏ nhãn | 0,84998 / 0,49801 | −0,05176 [−0,06327 đến +0,00447] | +0,04005 [−0,34055 đến +0,07945] | 9.928 | 1.159 |
| comp (5/7) | 7,98377 | Bỏ stem | 0,57528 / 0,57528 | −0,01050 [−0,09145 đến +0,00168] | −0,01412 [−0,64613 đến +0,08918] | 9.579 | 749 |
| comp (5/7) | 7,98377 | Bỏ nhãn | 0,53051 / 0,53051 | −0,00136 [−0,09820 đến +0,00231] | −0,02887 [−0,79417 đến +0,00661] | 9.832 | 1.337 |
| volume (17/18) | 7,76187 | Bỏ stem | 0,50330 / 0,50330 | +0,00325 [+0,00006 đến +0,01355] | +0,02460 [−0,02531 đến +0,31473] | 8.413 | 6.954 |
| volume (17/18) | 7,76187 | Bỏ nhãn | 0,58882 / 0,58882 | −0,00489 [−0,02963 đến −0,00041] | −0,07697 [−0,34033 đến +0,00934] | 9.996 | 187 |

Mỗi hiệu lấy điểm bản đầy đủ trừ điểm đối chứng. Từng nhóm dùng các biến thể đơn đủ điều kiện của FOCUS, rồi cân đều bài. Bộ 10.000 lượt lấy lại nguồn dùng seed 20261120. Từng lượt xét mọi nghiệm trên năm mức w. Bảng ghi nghiệm mạnh nhất cho từng chỉ số trên đường trung bình. CI95 dùng các lượt có giao, còn lượt thiếu giao góp 0 vào số lần cả hai hiệu dương trên mẫu số 10.000.

Lượt CPU private dùng bốn batch PQ/fast gốc, gồm E3 cho các arm dùng lại PCM ở w=0. Đây là kết quả thăm dò trên DEV_FIT thuộc dữ liệu SonicMaster đã thấy khi huấn luyện. C2-147 đã khóa w=0,50 trước phép so. [Bảng FOCUS và các ablation trước đó](../sc203-c3-v34-ablations-paired32-r2/SUMMARY.md)
