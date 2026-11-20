# G1 v34 · DRAFT_E0_REQUIRED

G1 đánh giá IAD thực dụng trên hợp FOCUS và panel vocal, với hai đối chứng chính là đường blend X/S tại PQ khớp và DFT0. Số lần mở DEV_GATE hiện bằng **0**. Phần thiết kế dưới đây có hiệu lực trước outcome. Nhãn LOCKED chỉ được ghi khi có E0 DEV_FIT32 để chọn n và biên NI, bằng commit trước khi C3 mở DEV_GATE.

## Quần thể và điểm vận hành

FOCUS đã khóa tại `0096927e2665a03bf21786d93b3a0c1c21c72ce6`. Bốn loại là dark, xband, comp, volume. Lấy hợp hàng đơn lỗi đủ điều kiện với tất cả các hàng của nguồn có nhãn vocal. Khử trùng hàng, trung bình trong nguồn rồi cân đều nguồn. Có 256 nguồn đủ điều kiện trong DEV_GATE và 522 trong CONFIRM. Đây là số có thể lấy, chưa ấn định số đem chấm. Mười lăm loại ngoài FOCUS được báo trong bảng đủ 19 loại. Chúng không có quyền đổi verdict. Panel vocal có phân tích riêng theo ba separator. [Quy tắc chọn và đếm](../v34/FOCUS_v34.md)

C2 freeze checkpoint, commit và một w vận hành của IAD dùng latent dự đoán. C4 freeze DFT0 thực dụng dùng cùng latent, lưới blend 0,0–1,0 bước 0,1 và cách render. C3 pin harness, support, membership từng event, endpoints, cách xử lý thiếu và phiên bản FOCUS. Dữ liệu huấn luyện SonicMaster bao gồm nguồn của các split nội bộ.

## So sánh chính

- **Blend tại PQ khớp.** Ở PQ của điểm IAD đã freeze, so Mel-SSIM và Multi-Mel-SNR với đường blend. Nội suy giữa hai alpha kề trong thứ tự alpha, tính lại PQ và hai phép nội suy trong từng draw theo nguồn. Khi nhiều đoạn cắt mục tiêu, muốn phát biểu vượt đường biên thì đánh bại giá trị fidelity tốt nhất của các đoạn hợp lệ cho từng endpoint. Không ngoại suy. Đoạn phẳng đúng tại PQ mục tiêu thì dùng đầu mút mạnh hơn cho từng endpoint. Thiếu giao hoặc bootstrap mất support phải báo đầy đủ, chưa được tuyên bố superiority. C3 hiệu chuẩn functional và cách xử lý draw không xác định trên E0 trước LOCKED. [Kế hoạch thống kê](STATS_PLAN.md)
- **DFT0.** Trên cùng nguồn, latent, support và ngân sách huấn luyện, yêu cầu IAD hơn DFT0 trên cả hai endpoint fidelity và giữ PQ trong biên NI đã khóa. DFT0 là điểm vận hành đo thực. Tách nhãn E2 oracle khỏi E3 thực dụng. Báo riêng khác biệt số tham số học.
- **So với S.** Bỏ hai ngưỡng +0,03 Mel-SSIM và +0,5 dB so với S khỏi GO. Blend alpha 0,2 đã vượt cả hai ngưỡng trên E0 thăm dò bốn nguồn. Vẫn báo các hiệu IAD − S để giải thích độ lớn thực tế. [Số và CI95 của E0](E0_REVIEW.md)
- **Quy lợi ích cho thông tin trong X.** GO là quyết định thực dụng. Chỉ viết rằng thông tin riêng trong X mang lại lợi ích khi IAD hơn đối chứng IAD-S cùng kiến trúc và recipe trên hai endpoint ở PQ khớp. C2/C4 freeze w hoặc lưới và support trên DEV_FIT; C3 ước lượng với cùng các source draw. Nếu thiếu support hoặc contrast, bài chỉ được nói về lợi ích của cấu hình IAD. IAD-shuffle kiểm tra thông tin gắn đúng với từng nguồn, bổ sung bằng chứng cho diễn giải này. DFT0 có số tham số khác nên không thay IAD-S cho claim cơ chế.

### Câu chữ về giọng hát và tầng VAE

R của C3 so với S đo mức giảm sai khác giọng của toàn pipeline trên phần vượt sàn F. Với câu hỏi riêng về VAE, đối chứng phù hợp là cùng latent sạch: ở E2, giữ E(C) cố định rồi so d(Cv sạch) với d(IAD oracle) đến giọng của C trong cùng separator. Một tỷ lệ mô tả có thể dùng tử số mean[d(Cv sạch) − d(IAD oracle)] và mẫu số mean[d(Cv sạch) − F], giữ các nguồn và draw chung. Báo hiệu tuyệt đối, từng model, mẫu số và trường hợp không xác định. Đây là contrast bổ trợ khi C3 đã pin trước score tương ứng; bất kỳ phân tích nào có outcome đã thấy phải ghi thăm dò. Không diễn giải R so với S của hệ thực dụng thành tỷ lệ lỗi do riêng VAE gây ra.

## Suy luận và bảo vệ chất lượng

Trước lần mở đầu, C3 lập panel event từ các source ID đủ điều kiện theo FOCUS_SHA. Dùng nhãn vocal và vector bốn cờ thuộc loại để cân bằng nguồn giữa các event; một nguồn xuất hiện trong một panel. Ghi seed/hash thứ tự trước outcome. Trên 256 nguồn có thể chia tối đa hai panel 128 nguồn bằng nhau nếu dùng hết cho G1. Ngay cả khi chia cân bằng, dark chỉ có 40 nguồn trên hai panel, volume có 54. Power cho một metric toàn hợp chưa bảo đảm NI bên trong từng loại hoặc chừa đủ panel cho G2. Chỉ xác lập số event, n và nhu cầu nguồn dự phòng sau khi tính đồng thời các điều kiện bằng E0, trước lần mở đầu.

C3 resample nguồn ghép cặp, cùng draw cho mọi arm và điểm lưới, 10.000 draw, seed 20261120. Báo CI95 mô tả và cận dùng để quyết định riêng. Bốn contrast superiority là hai fidelity × hai comparator. Dùng Holm ở mức alpha cho event theo STATS_PLAN, tối đa 0,0125/event trong ngân sách bốn lần mở của dự án. Cận NI phải cùng hướng “giá trị dương có lợi”, hoặc ghi tường minh cận trên khi metric thấp tốt hơn. Với bốn loại FOCUS, giữ metric đúng loại của SonicMaster (dark, xband, comp, volume), ViSQOL, raw KL, FAD-CLAP toàn functional và PQ. Báo LSD cùng endpoint vocal. Các biên ứng viên v33 chỉ để hiệu chuẩn. Không lấy CI thăm dò từ bốn nguồn làm biên có ý nghĩa cảm nhận.

E0 cần cung cấp độ phân tán và covariance ghép theo nguồn trên DEV_FIT32, support chất lượng, độ ổn định metric, xử lý thiếu và joint-GO power. C1 sẽ ghi vào bản LOCKED cỡ mẫu chính, membership/panel mới cho vòng hai, biên NI theo đơn vị của từng metric, support/interpolation và họ phép kiểm. Nếu n cần lớn hơn 256, chỉ xét nguồn dự phòng mù theo quy tắc đã chốt trước cổng. Không mở outcome để chọn n hoặc biên. Tách quyết định dừng vì độ chính xác không đủ khỏi kết luận khoa học về phương pháp.

### Biên theo loại được định nghĩa trước kết quả G1

Với mỗi lỗi đơn FOCUS, dùng sai số thuộc tính thấp tốt hơn của scorer SonicMaster: `attr.dark.abs_error_after`, `attr.xband.cosine_abs_error_after`, `attr.comp.abs_error_after`, `attr.volume.abs_error_after`. Trên các nguồn DEV_FIT đủ điều kiện của đúng loại và cùng support, ký hiệu B là sai số của X trừ sai số của S. Biên đề xuất trước kết quả gate là **10% của phần cải thiện có bằng chứng**: M = 0,10 × max(0, cận dưới CI95 ghép của B). Đây là lựa chọn vận hành của C1, nhằm giữ tối thiểu 90% phần hiệu chỉnh có căn cứ khi cho decoder nhìn X. Không coi biên này là ngưỡng nghe. Khi cận dưới của B không dương thì M=0, ghi rõ biên nghiêm ngặt và kiểm tính khả thi trong E0. C3-v34-012 đã điền bốn biên theo đúng công thức và đúng mask. Dùng giá trị đầy đủ trong CSV khi chấm.

| Loại FOCUS | n nguồn / cặp | B = sai số X − S [CI95] | Biên M cho sai số IAD − S |
|---|---:|---:|---:|
| dark | 8 / 8 | 0.0508401 [0.0175921, 0.0895101] | 0.0017592120777408127 |
| xband | 8 / 9 | 0.1173108 [0.0507621, 0.1896255] | 0.005076212119311095 |
| comp | 5 / 7 | 0.0503555 [0.0260702, 0.0748349] | 0.0026070193946361544 |
| volume | 17 / 18 | 0.1434775 [0.0928376, 0.2009897] | 0.009283760968212257 |

CI95 theo nguồn, 10.000 draw, seed 20261120. Các giá trị này theo đơn vị riêng của thuộc tính. [Bảng E0 theo loại của C3](../../outputs/lanes/c3/devfit32_v34/focus_type_margins.csv)

Với hiệu IAD − S thật bằng 0, xấp xỉ chuẩn cho riêng một phép NI cho thấy SD ghép phải không quá M × √n / (z₀,₉₈₇₅ + z₀,₈₀) mới có power xấp xỉ 80%. Ngay cả khi dùng hết nguồn DEV_GATE của từng loại, các trần SD lần lượt là dark 0.00361 (n≤40), xband 0.01509 (n≤84), comp 0.00780 (n≤85), volume 0.02213 (n≤54). Panel tách cho vòng hai làm các trần thấp hơn. Những số này là điều kiện lập kế hoạch từ biên và độ phủ, chưa phải SD quan sát của IAD hoặc joint power.

Ở G1, cận trên một phía của sai số IAD trừ sai số S phải nhỏ hơn M trên từng loại. Chỉ đưa bốn loại đã khóa vào luật AND. PQ và ViSQOL có thang riêng, FAD cần toàn bộ embedding theo nguồn; không dùng cùng công thức phần trăm để gộp chúng. [Scorer SonicMaster dùng trong C3](../../src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py)

## Hành động sau mỗi kết cục

| Kết cục | Điều kiện áp dụng sau khi luật đã khóa | Hành động |
|---|---|---|
| GO | Cả bốn superiority đồng thời đạt sau Holm, match PQ xác định và các điều kiện NI chất lượng/loại FOCUS đều đạt. | Sang P2, đánh giá ablation và tương tác đã định trước. Chỉ dùng câu chữ quy X khi qua IAD-S. |
| ITERATE, tối đa một lần | Vòng đầu chưa đạt GO, dấu hiệu fidelity thuận lợi so với comparator chính, không có harm đã xác nhận và đạt tiêu chí khả thi/độ bất định mà E0 sẽ cố định bằng số. | C2/C4 sửa trên DEV_FIT, freeze lại. C3 dùng panel độc lập đã pin trước. Không chọn w hoặc alpha từ DEV_GATE. |
| KILL → D2 | Đủ điều kiện áp luật mà không thuộc GO/ITERATE, có harm vượt biên theo luật, hoặc vòng sửa vẫn chưa GO. | C1 soạn D2_PLAN với ít nhất hai mô hình khác. Sự cố hạ tầng trước outcome được khắc phục riêng, số đã lộ vẫn tính là một lần mở. |

### E0 đã giao lần đầu

C3 đã giao fidelity baseline đủ 32 nguồn. Với blend α=0,2 trừ S, chênh lệch Mel-SSIM là +0,0292 [CI95 +0,0238, +0,0352] và chênh lệch Multi-Mel-SNR là +0,512 dB [+0,350, +0,671]. PQ hiện đo trên bốn nguồn, hiệu −0,132 [−0,254, −0,035]. R1 còn năm hàng đơn theo nhãn có hidden clipping nên không dùng bảng single_type đó thay cho mask FOCUS đã khóa. Số nguồn đủ 32 của fidelity chưa xác định được biến thiên PQ, giao đường blend hoặc power toàn luật trên quần thể đích. C1 sẽ khóa luật ngay khi E0 đủ để ấn định n và biên; FREEZE từng hệ thống là điều kiện mở sự kiện sau đó. [Bảng độ phân tán của C3](../../outputs/lanes/c3/devfit32_v34/e0_baseline_spread.csv)

### E0 trên hợp FOCUS và panel vocal

Theo C3-v34-006, trên 28 nguồn đủ điều kiện của DEV_FIT32, SD cho hiệu blend 0,2 trừ S là 0,01495 Mel-SSIM và 0,47861 dB Multi-Mel-SNR. Với PQ có bốn nguồn, SD bằng 0,15102. Trong phép t ghép một phía của riêng PQ, biên ứng viên −0,05, alpha 0,0125 và power 80% cho n=90 nếu hiệu thật bằng 0, **n=350 nếu hiệu thật −0,025**, n=42 nếu hiệu thật +0,025. Phương sai là proxy của baseline. Mức 350 lớn hơn cả 256 nguồn DEV_GATE đủ điều kiện. 56/56 lặp PQ cùng waveform khớp chỉ kiểm độ lặp scorer.

Trên mask khóa, với ba w có giao ở các trung bình, thử cố định đoạn blend lân cận đã làm 5.919–7.677 trên 10.000 draw mất support. Không loại các draw này để báo CI. C3 tiếp tục xét lại tất cả đoạn theo thứ tự alpha trong từng draw và hiệu chuẩn sai số ở quần thể đúng. C1 giữ n, biên NI cuối cùng và joint power còn mở; con số 90 chỉ là scenario. [Bảng lập kế hoạch](../../outputs/lanes/c3/devfit32_v34/focus_planning.csv) · [Hỗ trợ PQ trên FOCUS](../../outputs/lanes/c3/devfit32_v34/matched_pq.csv)

K4 trên toàn bộ bốn nguồn E2 (28 cặp) đã dựng lại tất cả các đoạn blend ở từng draw. Ở w=0,50/0,75/1,00 có lần lượt 1.239/34/0 draw mất giao. Chỉ w=1 có CI đầy đủ cho cả hai hiệu. Kết quả này thuộc oracle và quần thể bốn nguồn; E0 trên mask FOCUS ở mục trên dùng quần thể hàng khác. [K4 của C3](../../outputs/lanes/c3/devfit32_v34/e2_matched_pq_k4.csv)

FAD-CLAP đã có phép tính tham chiếu `paired_variants` trên bốn nguồn. Cv_FLOAT trừ S bằng +0,3114 [CI95 +0,0738, +0,5776], X trừ S bằng +0,0356 [−0,1311, +0,2352]. Đây là biến thiên giữa các hệ ở cohort nhỏ. Không dùng các giá trị đó như sai số số học hoặc coi chúng là biên NI của IAD. [Kết quả FAD toàn functional](../../outputs/lanes/c3/devfit32_v34/fad_e2_reference.csv)

FOCUS_SHA=`0096927e2665a03bf21786d93b3a0c1c21c72ce6`. SPLIT_SHA=`6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. Bốn biên NI theo loại đã có số. E0/PQ đủ nguồn, n theo joint-GO, các biên chất lượng cuối cùng và phương pháp suy luận cho matched-PQ còn mở. Các freeze hệ thống thuộc bước mở event. [Nhật ký cổng](GATE_LOG.md)
