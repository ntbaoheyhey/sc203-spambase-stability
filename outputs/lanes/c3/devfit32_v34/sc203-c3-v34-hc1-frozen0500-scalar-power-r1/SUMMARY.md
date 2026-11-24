Ở điểm prompt-vocal w=0,50 đã khóa, **cả năm cỡ mẫu đều có cận trên power dưới 80%** trong kịch bản thiết kế của C1 trên phân bố FOCUS của DEV_FIT. Ở n=256, 9.991/10.000 lượt vượt bốn phép so fidelity, còn 3.404/10.000 lượt vượt đồng thời cả bốn và sáu điều kiện bảo vệ đã đo. Cận trên tương ứng là **34,04% [CI95 Monte Carlo 33,12% đến 34,97%]**. Toàn luật còn yêu cầu ViSQOL và FAD-CLAP trên cùng lượt. [65 kịch bản E0](frozen_scalar_power.csv)

| Số nguồn giả lập | Qua bốn phép so fidelity / 10.000 | Power bốn phép so, % [CI95 MC] | Qua cả mười điều kiện / 10.000 | Cận trên power toàn luật, % [CI95 MC] |
|---:|---:|---:|---:|---:|
| 64 | 8.396 | 83,96 [83,23 đến 84,67] | 56 | 0,56 [0,43 đến 0,73] |
| 90 | 9.154 | 91,54 [90,98 đến 92,07] | 162 | 1,62 [1,39 đến 1,89] |
| 128 | 9.642 | 96,42 [96,04 đến 96,77] | 830 | 8,30 [7,78 đến 8,86] |
| 192 | 9.923 | 99,23 [99,04 đến 99,38] | 1.982 | 19,82 [19,05 đến 20,61] |
| 256 | 9.991 | 99,91 [99,83 đến 99,95] | 3.404 | 34,04 [33,12 đến 34,97] |

Kịch bản trên giả định +0,03 Mel-SSIM và +0,5 dB Multi-Mel-SNR trước cả blend 16 mức ở PQ khớp lẫn DFT0 w=1. ΔPQ so DFT0 bằng 0 và các chỉ số bảo vệ trung tính. Bốn phép so fidelity dùng Holm với α sự kiện 0,0125. Sáu kiểm định NI gồm PQ so DFT0, raw KL và bốn sai số thuộc tính so S. Ở cả năm n, mọi lượt kiểm tra của kịch bản này có giao PQ và đủ nguồn đúng loại cho mười điều kiện.

FOCUS gồm 28 nguồn/140 cặp DEV_FIT của nhạc SonicMaster đã thấy khi huấn luyện. Các hàng đơn đủ điều kiện là dark 8 nguồn/8 cặp, xband 8/9, comp 5/7 và volume 17/18. Ở mỗi n, C3 dùng hai bộ 10.000 lượt lấy lại nguồn, seed 20261120. Các CI95 Wilson trong bảng mô tả sai số Monte Carlo khi cố định phân bố FIT và bộ hiệu chuẩn. Độ phủ giao của lượt kiểm tra khớp cả 15 tổ hợp n và ΔPQ trong bảng hiệu chuẩn đã giao.

Khi dùng các hiệu đo được của ứng viên cho cả fidelity, PQ và sáu điều kiện bảo vệ, ở n=128 và n=256 đều có 0/10.000 lượt qua đủ mười điều kiện [cận trên CI95 Monte Carlo 0,0384%]. Đây là kịch bản độ nhạy. C1 giữ quyền quyết định G1 sau khi đối chiếu power toàn luật và cơ cấu nguồn GATE.

Bảng theo nguồn giao 25 phần tử hiệp phương sai, kèm tương quan, SD và CI95 bootstrap của SD. Trên 28 nguồn, SD của ΔPQ so DFT0 là 0,35539 [0,18749 đến 0,50114]. Bảng theo lượt giao 15 khối hiệp phương sai của các ước lượng, mỗi khối dùng chung các lượt kiểm tra đủ cả mười điều kiện ở n và ΔPQ tương ứng. Mỗi khối ghi số lượt có dữ liệu. [Hiệp phương sai theo nguồn](frozen_focus_covariance.csv) · [Hiệp phương sai của lượt mô phỏng](frozen_trial_covariance.csv)
