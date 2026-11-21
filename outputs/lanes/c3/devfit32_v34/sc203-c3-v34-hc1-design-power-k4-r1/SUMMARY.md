C3 đã tính lại từ điểm gốc và xác nhận cả năm cỡ mẫu dùng cho quyết định C1-143. Ở n=256, đúng **9.991/10.000 lượt** qua cả bốn phép so fidelity và **3.404/10.000** lượt qua thêm sáu điều kiện bảo vệ đã đo. Cận trên power toàn luật ở n này là **34,04% [CI95 Monte Carlo 33,12% đến 34,97%]**. Các số trích trong báo cáo thầy đã đủ K4. [Bảng kiểm độc lập](frozen_design_power_k4.csv)

| Nguồn giả lập | Lượt qua bốn / 10.000 | Lượt qua mười / 10.000 | Cận trên power, % [CI95 MC] |
|---:|---:|---:|---:|
| 64 | 8.396 | 56 | 0,56 [0,43 đến 0,73] |
| 90 | 9.154 | 162 | 1,62 [1,39 đến 1,89] |
| 128 | 9.642 | 830 | 8,30 [7,78 đến 8,86] |
| 192 | 9.923 | 1.982 | 19,82 [19,05 đến 20,61] |
| 256 | 9.991 | 3.404 | 34,04 [33,12 đến 34,97] |

C3 dùng PQ, Mel-SSIM, Multi-Mel-SNR, raw KL và bốn sai số thuộc tính của từng biến thể ở đúng checkpoint C2-147. Trên FOCUS 28 nguồn/140 cặp, các biến thể trong mỗi nguồn có cùng trọng số. Phép kiểm dùng hai bộ 10.000 lượt nguồn cùng seed 20261120 cho mỗi n. Kịch bản thiết kế giả định +0,03 Mel-SSIM và +0,5 dB trước mỗi đối chứng, ΔPQ bằng 0 và các guard trung tính.

Ở mỗi lượt, C3 tìm mọi nghiệm trên lưới blend 16 mức và lấy giá trị fidelity cao nhất riêng từng metric. Lần kiểm này đảo kiểm định đuôi có hiệu chỉnh cộng một thành ngưỡng hạng nguyên. Giá trị hòa ở ngưỡng và lượt null thiếu giao được xử lý theo phía bất lợi. C3 đếm bao nhiêu trong bốn kiểm định đạt từng bậc Holm ở α=0,0125 và dùng khoảng Wilson của SciPy. Số lượt và trạng thái đều khớp, sai khác số học lớn nhất dưới 6 × 10⁻¹⁷. Cận trên áp dụng cho phân bố nguồn FIT. ViSQOL và FAD-CLAP còn cần để tính power toàn luật. [Kết quả gốc được báo cáo](../sc203-c3-v34-hc1-frozen0500-scalar-power-r1/SUMMARY.md)
