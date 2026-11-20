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

## Suy luận và bảo vệ chất lượng

C3 resample nguồn ghép cặp, cùng draw cho mọi arm và điểm lưới, 10.000 draw, seed 20261120. Báo CI95 mô tả và cận dùng để quyết định riêng. Bốn contrast superiority là hai fidelity × hai comparator. Dùng Holm ở mức alpha cho event theo STATS_PLAN, tối đa 0,0125/event trong ngân sách bốn lần mở của dự án. Cận NI phải cùng hướng “giá trị dương có lợi”, hoặc ghi tường minh cận trên khi metric thấp tốt hơn. Với bốn loại FOCUS, giữ metric đúng loại của SonicMaster (dark, xband, comp, volume), ViSQOL, raw KL, FAD-CLAP toàn functional và PQ. Báo LSD cùng endpoint vocal. Các biên ứng viên v33 chỉ để hiệu chuẩn. Không lấy CI thăm dò từ bốn nguồn làm biên có ý nghĩa cảm nhận.

E0 cần cung cấp độ phân tán và covariance ghép theo nguồn trên DEV_FIT32, support chất lượng, độ ổn định metric, xử lý thiếu và joint-GO power. C1 sẽ ghi vào bản LOCKED cỡ mẫu chính, membership/panel mới cho vòng hai, biên NI theo đơn vị của từng metric, support/interpolation và họ phép kiểm. Nếu n cần lớn hơn 256, chỉ xét nguồn dự phòng mù theo quy tắc đã chốt trước cổng. Không mở outcome để chọn n hoặc biên. Tách quyết định dừng vì độ chính xác không đủ khỏi kết luận khoa học về phương pháp.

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

FOCUS_SHA=`0096927e2665a03bf21786d93b3a0c1c21c72ce6`. SPLIT_SHA=`6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571`. E0_DEV_FIT32, bảng NI dạng số, n, phương pháp suy luận cho matched-PQ và các freeze cho event còn thiếu. [Nhật ký cổng](GATE_LOG.md)
