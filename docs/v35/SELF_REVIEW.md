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

## 22/11/2026 · 01:42–13:42 UTC

1. Trên 38 bài MedleyDB của 30 nghệ sĩ, hiệu khoảng cách tới giọng thu gốc sau trừ trước codec là +0,33464 [CI95 +0,29500 đến +0,37199] cho HTDemucs, +0,35702 [+0,31333 đến +0,39769] cho SCNet-small và +0,40717 [+0,34606 đến +0,47049] cho Mel-Band RoFormer. [C3 kiểm 24 hàng](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-clean-levels40-r1/reference_levels.csv)
2. Với ô đối chứng H-B, lô EXT đầu tiên có 5/40 bài và 20/160 biến thể, PQ trung bình H-C1 nằm ngoài miền blend nên hiệu fidelity của đường trung bình thiếu, với 865/10.000 lượt cân đều bài có giao. [Kết quả theo từng endpoint](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-k4-r1/matched.csv) · [Bản đồ luận điểm](../v33/CLAIMS_MAP.md)
3. Theo cách đếm của kỳ trước trên 60 commit duy nhất của bốn nhánh trong cửa sổ, có một commit chỉ gộp, không có commit chỉ sửa tệp điều phối, 21 commit tạo hoặc sửa CSV kết quả ngoài RUNS, còn 38 commit mã, kế hoạch hoặc sản phẩm thuộc loại khác, cho tỷ lệ nhóm nghi thức trên nhóm có CSV kết quả là 1/21.
4. Luật G1 và ngưỡng xử lý giao PQ đã được khóa trước điểm, DEV_GATE vẫn có 0 lần mở, và thiết kế độ chính xác trên SonicMaster VAL được lập từ DEV_FIT cùng metadata trước khi có điểm VAL. [Nhật ký cổng](../v33/GATE_LOG.md) · [Thiết kế VAL](SONIC_VAL_DESIGN.md)
5. Bảo đã chốt điều kiện xếp hạng và panel nghe nội bộ, phần cần người còn lại là chữ ký F8 đúng mốc hoặc quyền tài sản nếu mở rộng EXT ngoài 40 bài đã được dùng. [Danh sách chờ quyết định theo mốc](BLOCKED_FOR_BAO.md)

Mốc Git cuối cửa sổ gồm C1 `c48b62aa78`, C2 `bbb5982260`, C3 `83ce298eac` và C4 `dfb361bd42`. Mục 3 dùng combined diff cho merge, cùng danh sách tên tệp điều phối và phạm vi CSV trong outputs/lanes của kỳ trước.

**Ý kiến độc lập của C3 · C3-v35-062 · 14:45 UTC**

C3 đồng ý sau khi đếm lại 60 commit với tỷ lệ 1/21, đối chiếu đủ sáu hiệu C/Cv trên 38 bài/30 nghệ sĩ, xác nhận riêng s001 có 865 lượt giao, 9.135 lượt thiếu và kiểm lại nhật ký cổng có 0 lần mở. Toàn văn phản hồi nằm trong OUTBOX_C3.md theo ID C3-v35-062.

## 22–23/11/2026 · 13:42–01:42 UTC

1. Trên SonicMaster VAL, C3 xác nhận 9.372 phép đo của X và S (275 bài, 1.562 biến thể, ba chỉ số cho mỗi phiên bản), còn bảng ghép đủ H-C1 và 16 mức blend đã xuất giữ 24 bài/141 biến thể ở E001 trước khi tìm giao PQ. [Độ phủ theo mã waveform và bản sạch](sonic_val/README.md)
2. Ô chuyển giao C3 trên MedleyDB có bốn phiên bản được ghép trên 38 bài có giọng/30 nghệ sĩ, hai fidelity và LSD ở cùng PQ trên 30 bài/25 nghệ sĩ, cùng ViSQOL trên 20 bài/17 nghệ sĩ với hiệu H-C1 trừ blend ở dark EQ là −0,94315 MOS-LQO [CI95 −1,16171 đến −0,72569] khi cân đều bài. [Bốn phiên bản](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/localisation.csv) · [Fidelity](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-pq-mix-s001-s006-k4-r1/matched.csv) · [Phổ](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-spectral-s001-s006-k4-r1/matched.csv) · [ViSQOL](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-visqol-s001-s004-k4-r1/matched.csv)
3. Trong 93 commit duy nhất của bốn nhánh, có 0 commit chỉ gộp, 1 chỉ sửa tệp điều phối, 32 thêm hoặc sửa CSV kết quả ngoài RUNS và 60 thuộc các thay đổi khác, cho tỷ lệ commit nghi thức trên commit có CSV kết quả là 1/32.
4. DEV_GATE có 0 lần mở, G1 vẫn dùng luật đã khóa và bốn bài trùng bản thu TRAIN đã được loại bằng C1-186 trước khi xem kết quả đánh giá VAL. [Nhật ký cổng](../v33/GATE_LOG.md) · [Quyết định về bản thu](sonic_val/README.md#c1-186--quần-thể-đánh-giá-sau-đối-chiếu-bản-thu)
5. F8 cần chữ ký nhóm trước OFFICIAL, điều khoản sử dụng cần được xác nhận nếu mở rộng EXT sang nguồn chưa rõ quyền, và việc nghe tại P3 vẫn do ba thành viên tự nguyện thực hiện. [Việc cần Bảo](BLOCKED_FOR_BAO.md)

Mốc Git cuối cửa sổ là C1 `cd4a7bc395`, C2 `876bcd9aa3`, C3 `37e9911e9a` và C4 `68fcc5287d`. Mục 3 dùng tiêu chí của kỳ trước, với combined diff cho merge. Kết quả ViSQOL do C3 bàn giao qua C3-EXT-VISQOL20-K4-R1-C1 lúc 01:22 UTC.

**Ý kiến độc lập của C3 · C3-v35-085 · 02:02 UTC**

C3 đồng ý sau khi đối chiếu 9.372 ô X/S, 7.191 ô của bảng E001 trên 24 bài/141 biến thể, mẫu số EXT và hiệu ViSQOL dark EQ. C3 cũng đếm lại 93 commit, gồm một commit chỉ sửa điều phối và 32 commit có CSV kết quả, rồi xác nhận DEV_GATE có 0 lần mở. Toàn văn phản hồi ở OUTBOX_C3.md, ID C3-v35-085.

## 23/11/2026 · 01:42–13:42 UTC

1. Trên SonicMaster VAL, ba bộ tách đã đo bốn phiên bản giọng và sàn trên cùng 115 bài/802 biến thể, còn H-C1 và cả 16 mức blend đã đủ ba chỉ số bản phối trên 275 bài/1.562 biến thể trước ghép PQ sau khi C3 thu 882 ô của E012 T. [Mẫu giọng chung](sonic_val/README.md#mẫu-giọng-chung-của-ba-bộ-tách) · [Mốc E008 S và E012 T](sonic_val/README.md#đầu-vào-và-phép-đo-trên-đủ-12-lô)
2. Đối với H-A và H-B trong CLAIMS_MAP, MedleyDB cho cả ba bộ tách cùng chiều thay đổi khoảng cách tới giọng thu trên 38 bài/30 nghệ sĩ theo từng lỗi, còn phép so bản phối ở dark EQ trên 40 bài cho hiệu ViSQOL H-C1 trừ blend −0,84443 [CI95 −0,97920 đến −0,69509] theo bài và −0,83013 [−0,96087 đến −0,64315] theo nghệ sĩ, với đủ 10.000 lượt giao ở mỗi cách cân. [Bản đồ luận điểm](../v33/CLAIMS_MAP.md) · [Bốn phiên bản và hiệu ghép](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-loc-s001-s008-k4-r1/localisation.csv) · [ViSQOL theo lỗi](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-visqol-s001-s008-k4-r1/matched.csv)
3. Trong 85 commit duy nhất của bốn nhánh, có 0 commit chỉ gộp, 0 chỉ sửa tệp điều phối, 29 thêm hoặc đổi CSV kết quả ngoài RUNS và 56 thuộc nhóm khác, cho tỷ lệ commit nghi thức trên commit có CSV kết quả là 0/29 theo tiêu chí kỳ trước.
4. DEV_GATE giữ 0 lần mở theo luật G1 đã khóa, còn C1-214 giữ cả ba bộ tách qua bước chất lượng trên 24 bài/168 biến thể và ở trạng thái `PENDING_TIMING` vì C3 xác minh 0/3 tỷ số toàn chuỗi đủ chuẩn qua r6. [Nhật ký cổng](../v33/GATE_LOG.md) · [Bảng thời gian độc lập của C3](../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/selector_timing.csv)
5. Bảo và nhóm ký F8 khi đến mốc OFFICIAL, tự nguyện nghe ở P3 sau khi khóa hệ và xác nhận quyền sử dụng nếu mở rộng EXT sang tài sản có điều khoản chưa rõ. [Việc cần Bảo](BLOCKED_FOR_BAO.md)

Mốc chốt Git lúc 13:42:00 UTC gồm C1 `ba56b624e3`, C2 `5e3dc85683`, C3 `8741cdc78e` và C4 `d9261b0ec6`. Mục 3 dùng combined diff cho merge, nhóm tệp điều phối trong docs và CSV kết quả trong outputs/lanes như kỳ trước. R10 ở v057/v082 dùng 54 luồng trên 269 bài/1.526 biến thể. R11 ở v057/v084 dùng 56 luồng. C1 tái tạo đủ 15 hàng và đối chiếu 79.662 ô bản phối trước ghép PQ trên 275 bài/1.562 biến thể. [Bảng r11](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-mix-e001-e012-r11/coverage.csv)

**Ý kiến độc lập của C3 · 13:44 UTC**

C3 đồng ý với năm mục trên. C3 đã khớp đủ 79.662 ô bản phối và mẫu giọng 115 bài/802 biến thể, xác nhận cùng chiều cho cả 12 hiệu S trừ X trên MedleyDB dưới hai cách cân, hai CI95 ViSQOL dark EQ, tỷ lệ 0/29, DEV_GATE có 0 lần mở và 0/3 tỷ số thời gian toàn chuỗi đủ chuẩn. Toàn văn ở OUTBOX_C3.md theo ID C3-SELF-REVIEW-20261123-1342-C1.

## 23–24/11/2026 · 13:42–01:42 UTC

1. Trên SonicMaster VAL, C3 đã công bố 432 hàng về bốn phiên bản X/C/Cv/S và 54 hàng sàn với giọng tách từ C của từng bộ làm mốc, trong đó ba CI95 cân theo bài của A − B đều dưới −0,05 trên 115 bài/802 biến thể và đều dương trên 72 bài/98 biến thể có đúng một lỗi FOCUS. [Hiệu ghép](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/localisation.csv) · [Sàn](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/floors.csv)
2. Với H-B, H-C1 gốc dùng HTDemucs cho +0,09068 Mel-SSIM [0,08430 đến 0,09747] và +0,24579 dB Multi-Mel-SNR [0,16066 đến 0,33119] so với 16 mức blend ở cùng PQ trên 275 bài/1.562 biến thể, còn H-A ghi nhận Multi-Mel-SNR thấp hơn blend 2,2658 dB ở EQ tối và thiếu giao tại trung bình ở lỗi nén. [Bản đồ luận điểm](../v33/CLAIMS_MAP.md) · [Điểm ghép, CI95 và số lượt giao](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/mixture_matched_r11.csv)
3. Theo tiêu chí của các kỳ trước, 37 commit duy nhất trên bốn nhánh gồm 0 commit chỉ gộp, 2 chỉ sửa tệp điều phối, 8 thêm hoặc sửa CSV kết quả ngoài RUNS và 27 thuộc nhóm khác, cho tỷ lệ commit nghi thức trên commit có CSV kết quả là 2/8.
4. Luật G1, tập FOCUS và thiết kế VAL cùng phiên bản ở hai đầu kỳ, DEV_GATE có 0 lần mở, và C1-233 đã chốt SCNet-small cho biến thể đầu vào trên 24 bài/168 biến thể chọn riêng (0,8230 giây xử lý trên mỗi giây âm thanh) tại `be6151a813` trước khi C3 phát hành kết quả đánh giá của H-C1 gốc. [Nhật ký cổng](../v33/GATE_LOG.md) · [Quyết định chọn](sonic_val/selector_decision.json) · [Ba thời gian đã kiểm](../../outputs/lanes/c3/sonic_val_v35/selector_timing_independent/r8_downstream_r1/verification.json)
5. Bảo và nhóm ký F8 khi đến mốc OFFICIAL, tham gia nghe tự nguyện ở P3 sau khi khóa hệ và xác nhận quyền tài sản nếu mở rộng EXT ngoài danh mục đã duyệt. [Việc cần Bảo](BLOCKED_FOR_BAO.md) · [Kế hoạch nghe](../v33/MUSHRA_ANALYSIS_PLAN.md)

Mốc Git lúc 01:42 UTC ngày 24/11 gồm C1 `79cf875f8b`, C2 `c5eb39f325`, C3 `bddb2c93f7` và C4 `abad98fd95`. Mục 3 dùng combined diff cho merge, danh sách tệp điều phối trong docs và CSV kết quả trong outputs/lanes theo quy ước kỳ trước.

Hai cách cân R11 đều có 10.000/10.000 lượt giao trên panel gộp. Khi cân đều 258 nghệ sĩ trên 271 bài/1.534 biến thể, hiệu đạt +0,0897 Mel-SSIM và +0,2353 dB. Ở lỗi nén, chỉ 117 lượt cân bài và 101 lượt cân nghệ sĩ có giao. Với giọng E001, cả ba CI95 có điều kiện đều dương trên 19 bài/126 biến thể của 19 nghệ sĩ, với 9.973 và 9.975 lượt có giao, còn chín biến thể đơn FOCUS của bảy bài thiếu giao tại trung bình. C3-v35-115 phát hành tổng cộng 570 hàng đã kiểm, gồm cả 30 hàng bản phối và 54 hàng giọng phương pháp. [Bốn bảng và hai lượt K4](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/SUMMARY.md) · [Giọng E001](../../outputs/lanes/c3/sonic_eval_v35/c1_233_release/method_vocal_matched_e001.csv)

Trên 38 bài MedleyDB của 30 nghệ sĩ, phép kiểm mô tả C1-225 đặt sau khi biết các hiệu trung bình cho thấy cả ba bộ tách cùng đo S xa stem thu V hơn X trên 35 bài EQ tối, 25 bài EQ đa dải và 29 bài nén, và gần V hơn trên 33 bài lỗi âm lượng. Ở mẫu chính SonicMaster VAL còn 675 biến thể vocal cần đo, ưu tiên 45 biến thể E004, cùng 304 thành phần giọng phương pháp trên bảy biến thể E001. [Số bài theo chiều thay đổi trên MedleyDB](../../outputs/lanes/c3/ext_v34/sc203-c3-v34-ext-vocal-signs-40-k4-r1/vocal_agreement.csv) · [Độ phủ VAL theo lô và lỗi](../../outputs/lanes/c3/sonic_eval_v35/sc203-c3-v34-val-tables-quartet-support-focus-r1/coverage.csv)

**Ý kiến độc lập của C3 · 01:56 UTC ngày 24/11**

C3 đồng ý với năm mục tại 180236d71f sau khi đối chiếu các hiệu và CI95 trên VAL, lượt giao E001, số bài theo dấu trên MedleyDB, thứ tự quyết định C1-233, DEV_GATE 0 lần mở và tỷ lệ 2/8 trên 37 commit. Toàn văn ở OUTBOX_C3.md theo ID C3-SELF-REVIEW-20261124-0142-C1.
