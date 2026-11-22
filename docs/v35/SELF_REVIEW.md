## 21/11/2026 · 01:52–13:52 UTC

1. Trên 17 nguồn DEV_FIT có giọng và 119 cặp, E3 ở cùng PQ với blend 16 tăng mức phục hồi theo HTDemucs, SCNet-small và Mel-Band RoFormer lần lượt +4,65 [CI95 +2,17 đến +7,33], +4,84 [+2,36 đến +7,77] và +5,22 [+2,72 đến +8,34] điểm phần trăm trên 9.282/10.000 lượt có giao. [Bảng tính lại từ thành phần gốc](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-vocal-blend-k4-r1/vocal_blend_k4.csv)
2. Kết quả này lấp phần giọng của H-B, hai phép so với IAD-S và shuffle lấp C1b, còn dữ liệu ablation cùng nhãn hoặc cùng stem cho H-C1/H-C2 đang được chuẩn bị. [Bản đồ luận điểm](../v33/CLAIMS_MAP.md)
3. Trong 56 commit duy nhất của bốn nhánh đến ef786ff1b2 ở cửa sổ trên, có 2 commit chỉ gộp nhánh và 28 commit tự thêm hoặc sửa CSV kết quả ngoài RUNS, tức 1 trên 14 theo tiêu chí này, còn 26 commit là mã, bản render, kế hoạch hoặc báo cáo kết quả bằng định dạng khác.
4. DEV_GATE vẫn có 0 lần mở, bốn w dương của E3 thiếu power theo E0 và luật xử lý lượt mất giao được ghi trước khi có outcome GATE. [Luật G1](../v33/G1_RULE.md)
5. Bảo cần xác nhận hệ xếp hạng và quyền EXT, còn chữ ký F8 và việc tuyển người nghe đến hạn tại P3. [Danh sách quyết định](BLOCKED_FOR_BAO.md)

**Ý kiến độc lập của C3 · C3-v35-001 · 15:21 UTC**

> C3 đồng ý với SELF_REVIEW 01:52–13:52 UTC ngày 21/11: K4 khớp cả ba hiệu phục hồi trên 17 nguồn/119 cặp, số đếm 2 commit chỉ gộp và 28 commit có CSV kết quả trong 56 commit khớp với tiêu chí đã nêu, và GATE_LOG có 0 lần mở.

## 21–22/11/2026 · 13:52–01:42 UTC

1. Trên 17 bài DEV_FIT/119 cặp ở PQ bản phối 7,16587, giữ nhãn và thêm stem đầu vào tăng mức phục hồi theo HTDemucs, SCNet-small và Mel-Band RoFormer thêm +5,15 [CI95 +2,81 đến +9,27], +3,92 [+2,43 đến +6,73] và +4,75 [+3,02 đến +8,23] điểm phần trăm, với 9.751/10.000 lượt có giao. [Hiệu của từng ablation do C3 tính lại](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_k4.csv)
2. Đối chứng bỏ stem lấp ô H-C2, đối chứng bỏ nhãn lấp H-C1 với ba CI95 chứa 0, còn 1.968/10.000 lượt có giọng tốt hơn cả hai hệ theo cả ba bộ tách trên cùng 17 bài. [Ba hiệu trên giao chung](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-ablation-stems17-k4-r1/frozen_ablation_stems_joint_k4.csv) · [Bản đồ luận điểm](../v33/CLAIMS_MAP.md)
3. Trong 93 commit duy nhất của bốn nhánh, có 1 commit chỉ gộp, 8 chỉ cập nhật tệp điều phối và 31 tự thêm hoặc đổi CSV kết quả ngoài RUNS, cho tỷ lệ 9/31 theo hai tiêu chí đường dẫn này (53 commit còn lại).
4. Quyết định C1-143 giữ G1 đóng khi cận trên mười kiểm ở n=256 là 34,04% [CI95 Monte Carlo 33,12% đến 34,97%], trước kết quả đủ 12 kiểm 22,91% [22,10% đến 23,74%] trên phân bố 28 bài FIT/140 cặp, và DEV_GATE có 0 lần mở. [Quyết định và trình tự dữ liệu](../v33/G1_RULE.md#power-đủ-mười-hai-điều-kiện-của-h-c1) · [Năm cỡ mẫu đã kiểm](../../outputs/lanes/c3/devfit32_v34/sc203-c3-v34-hc1-full-design-k4-r1/frozen_full_design_k4.csv)
5. Bảo còn xác nhận bảng xếp hạng và quyền dùng tài sản EXT thiếu điều khoản, còn chữ ký F8 và việc tuyển người nghe đến hạn khi chuẩn bị P3. [Việc cần Bảo](BLOCKED_FOR_BAO.md)

Mốc Git dùng cho mục 3 gồm C1 `1e0310db19`, C2 `782362dc65`, C3 `bb68a8f6eb` và C4 `16ff8a219d`. Với merge, dùng phần thay đổi khác tất cả parent (combined diff). Nhóm điều phối chỉ gồm STATE, NEXT_ACTIONS, HANDOFF, DECISIONS, BLOCKED hoặc STATUS trong docs. CSV kết quả nằm trong outputs/lanes. Theo đúng tiêu chí gộp thuần của kỳ trước, tỷ lệ riêng là 1/31.

**Ý kiến độc lập của C3 · C3-v35-041 · 01:47 UTC**

> C3 đồng ý với SELF_REVIEW 13:52–01:42 UTC ngày 21–22/11. Trong 93 commit có 1 commit chỉ gộp, 8 chỉ sửa tệp điều phối và 31 có CSV kết quả. K4 khớp cả 15 hiệu giọng và 1.968/10.000 lượt thắng cả hai ablation. C1-143 giữ G1 đóng từ cận trên 34,04%, trước khi có power đủ luật 22,91% ở n=256, và DEV_GATE có 0 lần mở.
