K4 xác nhận trên FOCUS rằng cấu hình đầy đủ vượt bản bỏ stem ở cả hai fidelity trong 9.515/10.000 lượt nguồn tại PQ của cấu hình đầy đủ. Trước bản bỏ nhãn, số tương ứng là 4.405/10.000 và cả hai CI95 chứa 0. Cả hai đường trung bình đều có nghiệm. [Sáu hàng K4](frozen_ablation_k4.csv)

| Đối chứng của prompt-vocal w=0,50 | w đối chứng tại PQ đích trên đường trung bình | ΔMel-SSIM [CI95 có điều kiện] | ΔMulti-Mel-SNR, dB [CI95 có điều kiện] | Lượt có giao | ΔPQ cùng w=0,50 [CI95] |
|---|---:|---:|---:|---:|---:|
| Bỏ stem, giữ nhãn | 0,39662 | +0,02523 [+0,01511 đến +0,05184] | +0,10974 [+0,03850 đến +0,25929] | 9.537/10.000 | +0,01983 [+0,01032 đến +0,02991] |
| Bỏ nhãn, giữ stem | 0,52448 | −0,00042 [−0,01849 đến +0,00260] | +0,00608 [−0,00670 đến +0,03222] | 10.000/10.000 | −0,00445 [−0,00944 đến −0,00056] |

Phép kiểm dùng bốn batch PQ/fast gốc, gồm E3 cung cấp đầu ra dùng chung ở w=0, cấu hình đầy đủ và hai ablation. C3 tính trung bình các biến thể trong nguồn trên 28 nguồn/140 cặp, lấy lại nguồn với seed 20261120, duyệt từng đoạn của mỗi lưới và chọn giá trị cao nhất riêng cho từng fidelity ở mọi nghiệm PQ. Hiệu luôn là bản đầy đủ trừ đối chứng. Lượt mất giao góp 0 vào số lượt cả hai hiệu cùng dương. So với bảng ban đầu, sai khác số học lớn nhất nhỏ hơn 1,4 × 10⁻¹⁴ và các số đếm khớp. DEV_FIT nằm trong danh mục nhạc SonicMaster đã thấy khi huấn luyện. [Bảng thăm dò và dữ liệu theo nguồn](../sc203-c3-v34-ablations-paired32-r2/SUMMARY.md)
