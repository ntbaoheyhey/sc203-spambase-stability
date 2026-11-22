C1-154 đã khớp K4 ở cả 12 hiệu của H-C1 w=0,50 trước hai ablation tại PQ riêng của dark, comp và volume. C3 tính lại từ điểm từng biến thể trên Kaggle. Cả 12 CI95 có điều kiện, các nghiệm mạnh nhất riêng cho từng chỉ số, số lượt giao và số lượt cả hai hiệu dương đều khớp. [12 hàng K4](frozen_ablation_types_k4.csv)

Ba hiệu Mel-SSIM được C1 chọn cho Phần II cho thấy ảnh hưởng của stem và nhãn khác nhau theo nhóm lỗi.

| Nhóm (bài/cặp) | Đối chứng | PQ bản đầy đủ | w đối chứng cho Mel-SSIM | ΔMel-SSIM [CI95 có điều kiện] | Lượt có giao / 10.000 | Cả hai fidelity dương / 10.000 |
|---|---|---:|---:|---:|---:|---:|
| dark (8/8) | Bỏ stem | 7,92003 | 0,84856 | −0,05253 [−0,06248 đến −0,00619] | 8.784 | 19 |
| volume (17/18) | Bỏ stem | 7,76187 | 0,50330 | +0,00325 [+0,00006 đến +0,01355] | 8.413 | 6.954 |
| volume (17/18) | Bỏ nhãn | 7,76187 | 0,58882 | −0,00489 [−0,02963 đến −0,00041] | 9.996 | 187 |

Trước bản bỏ nhãn trên dark, nghiệm mạnh nhất cho Mel-SSIM là w=0,84998, còn cho Multi-Mel-SNR là w=0,49801. Trên comp (5 bài/7 cặp), cả bốn CI95 chứa 0. Sáu CI95 của hiệu Multi-Mel-SNR trên cả ba nhóm đều chứa 0. [Bảng gốc chứa mọi nghiệm và giá trị nội suy](../sc203-c3-v34-ablations-matched-types-r1/ablation_matched_types.csv)

Ba nhóm gồm 24 bài DEV_FIT khác nhau và 33 biến thể đơn đủ điều kiện trên các bài SonicMaster đã thấy khi huấn luyện. K4 dùng trung bình biến thể trong từng bài, rồi lấy lại bài theo cặp 10.000 lượt với seed 20261120. Lượt thiếu giao góp 0 thắng. Chương trình dùng bốn batch PQ/fast gốc, phục hồi điểm ở w=0 bằng alias PCM đã ghi và xét từng đoạn của lưới năm w. Các số trên là ước lượng theo nhóm lỗi trên DEV_FIT.
