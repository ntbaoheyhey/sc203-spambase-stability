---
title: "SonicMaster — lỗi còn lại và nguồn gây lỗi"
subtitle: "Bản nháp báo cáo mentor — chưa giao bản cuối"
date: "17/11/2026 · giờ Việt Nam"
lang: vi
fontsize: 11pt
geometry: margin=19mm
mainfont: Arial
sansfont: Arial
monofont: Menlo
colorlinks: true
---

# 1. Giọng robot và hai nhóm lỗi bổ sung

**Trả lời hiện tại:** chưa đủ bằng chứng để xác nhận giọng robot hoặc hai nhóm lỗi khác. Kiểm suy giảm nhạc cụ đủ 40 nguồn nhưng thiếu bộ phát hiện thứ hai đạt chuẩn. Chín lượt kiểm khác dừng sớm, đang phục hồi checkpoint. Chưa xác định không có nghĩa là “không có lỗi”.

**Tóm tắt giới hạn bắt buộc:** Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.

Ở bản nháp này, **chưa có cặp bộ phát hiện nào được chấp nhận**. Nghiên cứu không thực hiện nghe bằng người.

| Checklist yêu cầu mentor / trợ giảng | Đã kiểm và bằng chứng | Còn thiếu |
|---|---|---|
| Giọng robot + hai lỗi phổ biến, gồm nhạc không lời | [Chưa xác nhận nhóm](MACHINE_LISTENING_VALIDATION.md) | Hai bộ phát hiện đạt chuẩn trên đúng miền |
| 150–200 mẫu cân bằng | [x] [192 nguồn, 12 ô × 16](W1_AUDIO.md) | Không thiếu thiết kế mẫu |
| Bảng lỗi đầu vào và đầu ra | [Đã khóa quy tắc](MACHINE_LISTENING_PROTOCOL_v2.md) | Nhãn và nguồn gây lỗi |
| Bốn metric theo nhóm lỗi | [x] [Metric toàn bộ 192 nguồn](W3_METRICS.md) | Các nhóm lỗi được xác nhận |
| SonicMaster so với chỉ mã hóa–giải mã | [x] [So sánh toàn bộ panel](W3_METRICS.md) | So sánh theo nhóm lỗi |
| Hạn chế bài gốc / OpenReview | [Đã đọc phụ lục A.10](https://arxiv.org/html/2508.03448v5#A10) | Phản biện chưa xác minh lại trực tiếp |
| Nhật ký, siêu tham số và thời gian | [x] [Nhật ký](../../outputs/v25/RUN_REGISTRY.index.json), [thời gian 62/62 cấu hình](HYPERPARAM_IMPORTANCE.md) | Hoàn tất các phép đổi một yếu tố và tương tác |
| Hội nghị A/A* | [x] [ICML 2027, A*](VENUE_CHECK.md) | Chưa có kết quả phương pháp đủ để nộp |

*Bảng phân nhóm tạm thời; không phải bảng tỷ lệ lỗi. Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.*

**Các con số đã kiểm:** kiểm suy giảm nhạc cụ đủ 40 nguồn và 2.800 cặp. Bộ phát hiện theo mức năng lượng đạt chuẩn; bộ ViSQOL có AUC 0,6181 trên nền qua codec, dưới ngưỡng 0,85. Chưa đủ cặp độc lập để điền tỷ lệ lỗi.

**Mốc chốt:** 17/11 lúc 23:59 giờ Việt Nam. Sau mốc này chỉ các bộ phát hiện được chấp nhận mới tạo nhãn hiện diện. Nếu không đủ điều kiện, báo cáo ghi “chưa được xác nhận”, giữ nguyên tiêu chí. [Bằng chứng kiểm chứng](MACHINE_LISTENING_VALIDATION.md).

\newpage

# 2. Bộ 192 mẫu cân bằng

**Trả lời:** đã chuẩn bị đủ **192 nguồn độc lập**, chia đều theo sáu nhóm suy giảm đầu vào và có/không có giọng hát. Mỗi ô có 16 nguồn. Có thêm 16 lần chấm lặp để kiểm tính ổn định; các lần lặp không làm tăng cỡ mẫu thống kê.

| Nhóm suy giảm đầu vào | Có giọng hát | Không có giọng hát | Tổng |
|---|---:|---:|---:|
| Biên độ | 16 | 16 | 32 |
| Dải động | 16 | 16 | 32 |
| Cân bằng tần số | 16 | 16 | 32 |
| Nhiều suy giảm kết hợp | 16 | 16 | 32 |
| Âm vang | 16 | 16 | 32 |
| Không gian stereo | 16 | 16 | 32 |
| **Tổng** | **96** | **96** | **192** |

**Đã kiểm:** danh sách mẫu được khóa trước khi đo. Mỗi nguồn có bản sạch tham chiếu, đầu vào suy giảm, bản chỉ qua bộ mã hóa–giải mã, bản sạch qua bộ mã hóa–giải mã và đầu ra SonicMaster. Tám phần chấm điểm đã hoàn tất và được kiểm hash.

**Giới hạn:** đây là mẫu cân bằng để mô tả lỗi, không mặc nhiên đại diện cho tỷ lệ lỗi tự nhiên trong toàn bộ dữ liệu. Nhãn có/không có giọng hát là nhãn máy đã có; không phải đánh giá của người nghe.

Các mẫu này thuộc tập kiểm tra chính thức và **chỉ dùng mô tả**. Không dùng chúng để học ngưỡng phát hiện, chọn cấu hình hoặc chọn phương pháp mới. Các quyết định đó phải dựa trên nguồn thuộc tập huấn luyện, tách biệt theo nguồn.

[Bộ mẫu và nguồn gốc audio](W1_AUDIO.md); [danh sách 192 mẫu](../../outputs/v25/sample_192.csv). Audio được giữ riêng tư trên Kaggle.

\newpage

# 3. Lỗi đầu vào, lỗi đầu ra và nguồn gây lỗi

**Trả lời:** đã có đủ các phiên bản audio để đối chiếu, nhưng bảng lỗi theo từng mẫu còn chờ các bộ phát hiện được chấp nhận tại mốc chốt. Hiện chưa có tỷ lệ có thể quy cho đầu vào, bộ mã hóa–giải mã hoặc bộ sinh.

| Kết luận cần trong bảng | So sánh dùng để xác định | Tình trạng |
|---|---|---|
| Lỗi đã có ở đầu vào | Đầu vào suy giảm so với bản sạch | Chưa xác định |
| Lỗi có sẵn và chưa được sửa | Cùng lỗi ở đầu vào và đầu ra SonicMaster | Chưa xác định |
| Lỗi xuất hiện từ bộ mã hóa–giải mã | Bản sạch qua bộ mã hóa–giải mã so với bản sạch | Chưa xác định |
| Tương tác giữa mã hóa và suy giảm đầu vào | Đối chiếu thêm bản chỉ mã hóa–giải mã của đầu vào | Chưa xác định |
| Lỗi xuất hiện sau bộ sinh | Đầu ra SonicMaster so với các đối chứng trên | Chưa xác định |

*Bảng quy tắc phân loại, chưa có tỷ lệ đo. Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.*

**Các con số đã kiểm:** 192 nguồn × 5 phiên bản; các phần giọng hát và nhạc cụ đã tách đủ 960 định danh, khớp đúng nguồn. Chưa có nhãn hiện diện được xác nhận. Các phiên bản của cùng nguồn luôn đi cùng nhau trong phép so sánh.

**Giới hạn:** hai bộ phát hiện phải độc lập về họ phương pháp, đạt kiểm chứng trên đúng miền dữ liệu và đủ đồng thuận. Một bộ phát hiện đơn lẻ chỉ cung cấp mô tả; không tự tạo nhãn khẳng định. Bất đồng, thiếu miền kiểm chứng hoặc thiếu phép đo phải để “chưa xác định”.

Không có đầu ra tương ứng của chương trình chạy chính thức cho toàn bộ bộ mẫu này; vì vậy chưa thể quy lỗi cho cách chia và ghép đoạn audio của chương trình đó. Kết quả chẩn đoán riêng đã được lưu trong phụ lục.

[Quy tắc nhãn và nguồn gây lỗi](MACHINE_LISTENING_PROTOCOL_v2.md). Bảng cuối sẽ giữ định danh nguồn, miền, nhãn, lý do thiếu và nguồn bằng chứng.

\newpage

# 4. Bốn metric và SonicMaster so với chỉ mã hóa–giải mã

**Trả lời:** đã hoàn tất chấm và tổng hợp trên 192 nguồn. SonicMaster có điểm tốt hơn bản chỉ mã hóa–giải mã ở cả bốn metric và ViSQOL trong phép so sánh mô tả toàn bộ panel. Chưa có bảng theo nhóm lỗi vì các nhóm chưa được xác nhận.

| Metric và chiều tốt hơn | SonicMaster [CI95] | Chỉ mã hóa–giải mã [CI95] |
|---|---|---|
| FAD ↓ | 0,305 [0,304; 0,344] | 0,393 [0,395; 0,451] |
| KL × 1.000 ↓ | 0,716 [0,628; 0,813] | 3,382 [2,728; 4,084] |
| Mel-SSIM ↑ | 0,630 [0,621; 0,640] | 0,586 [0,571; 0,600] |
| PQ ↑ | 7,807 [7,738; 7,874] | 7,150 [6,991; 7,305] |
| ViSQOL ↑ | 3,909 [3,870; 3,947] | 3,623 [3,542; 3,700] |

*Bảng mô tả toàn bộ 192 nguồn, chưa phân nhóm lỗi. Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.*

**Chênh lệch đã kiểm:** SonicMaster trừ bản chỉ mã hóa–giải mã: PQ 0,657 [0,538; 0,783]; ViSQOL 0,286 [0,229; 0,348]; FAD -0,088 [-0,122; -0,078].

**Giới hạn:** khoảng tin cậy 95% dùng bootstrap theo nguồn, mô tả và chưa hiệu chỉnh đa so sánh. FAD có sai lệch ở cỡ mẫu hữu hạn; bootstrap không loại bias và khoảng percentile có thể không chứa ước lượng điểm. Kết quả panel không được dùng chọn hoặc chỉnh phương pháp.

**Khác biệt giữa các nhóm đầu vào:** lợi thế trung bình không đồng đều. Trong 32 nguồn có suy giảm stereo, SonicMaster trừ bản chỉ mã hóa–giải mã có ViSQOL -0,149 [-0,172; -0,129]; khoảng của PQ và FAD chứa 0. Đây là nhóm đầu vào đã khóa, chưa phải một nhóm lỗi đầu ra được xác nhận. Bảng đầy đủ cho sáu nhóm và hai miền có/không có giọng hát nằm trong liên kết dưới.

**Kiểm thực thi:** 16 mẫu lặp tạo 80 phép đối chiếu theo phiên bản; 2.960 giá trị giống hệt. Bản tổng hợp dùng trực tiếp công thức FAD đã khóa; không dùng công thức tăng tốc không đạt parity. [Bảng đầy đủ và bằng chứng](W3_METRICS.md).

Bảng theo nhóm lỗi và nguồn gây lỗi sẽ được điền chỉ khi có bộ phát hiện đủ chuẩn; nếu thiếu, giữ “chưa xác định”.

\newpage

# 5. Hạn chế của SonicMaster và nội dung phản biện

**Trả lời:** đã đọc phần hạn chế của bài SonicMaster; truy cập trực tiếp thảo luận phản biện vẫn bị chặn bởi bước xác minh trình duyệt. Không ghi phần phản biện là đã đọc đầy đủ.

| Nội dung | Điều đã biết | Giới hạn đối với báo cáo này |
|---|---|---|
| Biểu diễn tiềm ẩn | Tác giả nghi là nút thắt gây giọng robot và giảm khả năng hiểu lời | Chưa chứng minh cơ chế trên panel này |
| Chia và ghép đoạn | Bài gốc nêu âm lượng thiếu nhất quán theo thời gian | Không quy mọi lỗi cho phần ghép đoạn |
| Dữ liệu và văn hóa | Thiên về nhạc phương Tây; suy giảm mô phỏng chưa bao quát thực tế | Chưa suy rộng ra ngoài dữ liệu hiện tại |
| Ngôn ngữ và chức năng | Từ vựng điều khiển và 19 loại suy giảm còn hạn chế | Chưa kiểm mọi cách mô tả hoặc loại lỗi |
| Phạm vi mastering | Tập trung từng bản nhạc; chưa giải quyết nhất quán cả album | Không đại diện toàn bộ quy trình chuyên nghiệp |
| Phản biện về phạm vi, dữ liệu tổng hợp và tính mới | Tóm tắt do reviewer của nhóm bàn giao | **Chưa xác minh lại trực tiếp** OpenReview |
| Đánh giá bằng người nghe | Chưa thực hiện | Là công việc tương lai của nhóm, không phải bằng chứng hiện tại |

**Nguồn đã đọc:** [SonicMaster, bản v5, phần hạn chế và phụ lục A.10](https://arxiv.org/html/2508.03448v5#A10). [Trang thảo luận OpenReview](https://openreview.net/forum?id=T0HjpdCPxU) còn yêu cầu xác minh khi đối soát ngày 16/11. Các điểm số và kết luận phản biện được bàn giao không được dùng như trích dẫn đã kiểm mới. Phụ lục A.10 xem nút thắt ở biểu diễn tiềm ẩn là giả thuyết cần kiểm thêm; không coi đó là kết luận của panel này.

**Tóm tắt OpenReview — chưa xác minh lại trực tiếp:** bản bàn giao ghi quyết định accept, các điểm 3, 3, 4; các điểm yếu là phạm vi/thuật ngữ, dữ liệu tổng hợp và thiếu tính mới kiến trúc. Đây là thông tin được bàn giao, chưa được dùng làm trích dẫn nguyên văn hoặc bằng chứng đã đối chiếu độc lập. [Nguồn bàn giao và phạm vi xác minh](REQUEST_v25j.md).

**Các con số liên quan:** ba phương án hậu xử lý đã thử trước đây đều bị loại theo tiêu chí khóa trước. Một phương án chỉ tăng ViSQOL khoảng 0,00093 nhưng làm FAD xấu đi khoảng 0,0444; không đủ để gọi là cải tiến.

**Bài học:** kéo đầu ra gần đầu vào hơn chưa chứng minh phục hồi chi tiết bị mất trong bộ mã hóa. Sau báo cáo, hướng thử tiếp theo cần có học tham số, chẳng hạn thích nghi bộ giải mã, với tiêu chí khóa trước và nguồn huấn luyện mới. Chưa khởi động phương án mới trong giai đoạn tập trung báo cáo.

\newpage

# 6. Yêu cầu của trợ giảng và việc còn lại

**Trả lời:** đã phân tích năm seed và mười lăm phép đổi một yếu tố trên cùng 64 nguồn. Dùng FP16 cho bộ mã hóa–giải mã làm FAD tăng vượt ngưỡng đã khóa. Chuẩn hóa đầu vào không giảm độ lệch RMS trên tám nguồn clip được chỉ định trước. Chưa đủ dữ liệu để xếp hạng importance.

| Yêu cầu | Đã kiểm | Bước còn lại |
|---|---|---|
| Nhật ký từng lượt chạy | 34.624 hàng trong 7 CSV; có manifest, tham số và hash | Snapshot 17/11/2026 01:13 VN |
| Suy luận cho khảo sát siêu tham số | Đủ 62 cấu hình × 64 nguồn huấn luyện | Chấm CPU cho các đầu ra còn lại |
| Thời gian theo cấu hình | [Đủ 62/62 cấu hình, 3.968 bản ghi](HYPERPARAM_IMPORTANCE.md) | Không suy thời gian phiên từ độ trễ từng mẫu |
| Thay đổi một yếu tố | Gốc + 4 seed + 15 phép đổi một yếu tố đã phân tích | Hai cấu hình còn thiếu phân tích |
| Tương tác nhiều yếu tố | 8/40 cấu hình thay đổi đồng thời nhiều yếu tố đã phân tích đủ nguồn | Chỉ chạy fANOVA/PED-ANOVA nếu đủ 40/40 trước hạn |
| Hội nghị đích | ICML 2027, hạng A*, lịch đã đối soát | Chưa kết luận đóng góp hiện tại đủ tính mới |

**Cấu hình gốc trên 64 nguồn huấn luyện:** PQ 7,869 [7,734; 7,985], ViSQOL 3,917 [3,858; 3,972], FAD 0,321 [0,313; 0,376]; ngoặc vuông là khoảng tin cậy 95%. Đây không phải kết quả của bộ 192 mẫu.

**Thời gian cấu hình gốc:** trung bình 5,775 giây/mẫu [5,723; 5,827], CI95 theo nguồn. Số này đo thời gian engine trong các phiên đã chạy; không gồm toàn bộ đọc/ghi dữ liệu, xếp hàng hoặc thời gian của cả phiên. Bảng 62 cấu hình và định nghĩa đầy đủ ở bằng chứng liên kết trên.

**Hiệu ứng so với gốc:** guidance 2 có ΔPQ −0,120 [−0,221; −0,045]. FP16 cho bộ mã hóa–giải mã, riêng hoặc kèm transformer, có ΔFAD +0,146 [0,112; 0,184], vượt tolerance 0,002. Prompt rỗng tăng PQ 0,0245 [0,0065; 0,0454] nhưng giảm ViSQOL 0,0287 [0,0072; 0,0540]. Các metric không đồng thuận; không chọn cấu hình từ các số này. [Đủ contrasts và CI](HYPERPARAM_IMPORTANCE.md).

**Chuẩn hóa biên độ:** trên đủ 8/8 nguồn clip, độ lệch tuyệt đối RMS so với bản sạch tăng thêm 7,46 dB [6,69; 8,30] khi chuẩn hóa đỉnh −1 dBFS và 15,36 dB [9,97; 20,65] khi chuẩn hóa −14 LUFS. Không đạt dự đoán giảm độ lệch. CI95 mô tả, chưa chỉnh đa so sánh; không suy rộng ngoài tám nguồn này.

**Độ dao động do seed:** percentile 95 của 10 chênh lệch cặp seed: PQ khoảng 0,0000000149; FAD khoảng 0,00000000170; ba metric còn lại bằng 0. Chỉ áp dụng cấu hình/cohort này; vượt floor gần 0 không tự có ý nghĩa thực tế.

**Mốc chốt:** điểm siêu tham số lúc **19/11, 18:00**; phân nhóm lỗi lúc **19/11, 23:59**; báo cáo cuối chậm nhất **20/11, 23:59**, đều giờ Việt Nam. Phần đến muộn được ghi trong phụ lục bổ sung có ngày, không sửa âm thầm bản đã chốt.

**Kế hoạch nộp bài, chưa phải quyết định nộp:** lịch ICML đã đối soát ngày 16/11 là abstract 14/01/2027, bài đầy đủ 22/01/2027, hạn AoE; phần chính 8 trang. Cần có kết quả phương pháp và đối chứng đủ mạnh trước khi đánh giá mức phù hợp. [Bảng venue và nguồn chính thức](VENUE_CHECK.md).

**Việc nhóm cần làm trước buổi mentor:** đọc bản cuối cùng các giới hạn đi kèm. Bản hiện tại vẫn là bản nháp; chưa xác nhận ba nhóm lỗi và chưa giao báo cáo cuối.

\newpage

# Phụ lục A. Kiểm chứng bộ phát hiện và thuật ngữ

**Trạng thái:** chưa có cặp tai được chấp nhận. Aggregate E2m COMPLETE: 40 nguồn TRAIN vocal, 2.800 cặp; raw được kiểm hash/identity/contract. DSP đạt gate: AUC C/Cv = 1,0000/0,9487; harmless FA = 5,0%/9,5%. ViSQOL không đạt: AUC Cv = 0,6181 [0,5725; 0,6787]; present = NA. E1–E9 gốc đều terminal CANCEL_ACKNOWLEDGED; giới hạn phiên 12 giờ chỉ là suy luận. Checkpoint đã kiểm: số nguồn hoàn tất E1–E9 lần lượt 9/18/14/20/15/18/19/19/19 trên 40. Raw và run IDs giữ nguyên; chỉ chuẩn hóa ledger CPU. Năm shard E1 đang chạy, năm shard E2 chờ lịch; E3–E9 có 49 shard cho 156 nguồn còn thiếu, đang gửi theo sức chứa tài khoản. Lượt E4 từng chưa xác định đã phục hồi: version 1 riêng tư, source SHA đúng; cùng gói đo tiếp tục chạy. Acceptance resume/union/resolver/routing đạt 18/18, 10/10, 9/9, 13/13 trên Kaggle. Chưa có full40 aggregate E1–E9; không dùng kết quả shard để adoption.

Gate v25k: AUC ở mức injection trung bình ≥ 0,85; swap ≥ 0,90; identical và harmless false alarms ≤ 10%, trên cả C và Cv. Ngưỡng học từ TRAIN; miền vocal không tự suy sang no-vocal. Raw worker verdict được giữ; review adoption kiểm đầy đủ gate trước khi nhận. Sau freeze, chỉ pair đã chấp nhận mới tạo presence; single-family hoặc miền chưa kiểm có present = NA.

**Giới hạn của phép đối chiếu metric:** nếu ViSQOL được chấp nhận làm tai thứ hai, nó đồng thời tham gia định nghĩa nhãn và bảng metric theo nhóm. Khi đó, liên hệ giữa nhãn với ViSQOL không phải bằng chứng độc lập về tính đúng của nhãn; các metric còn lại cũng chỉ được báo mô tả.

| Ký hiệu trong tài liệu kỹ thuật | Ý nghĩa |
|---|---|
| C / X | Bản sạch tham chiếu / đầu vào suy giảm |
| Cv / V | Bản sạch / đầu vào sau bộ mã hóa–giải mã |
| S / S_on | SonicMaster, đường chạy chuẩn đã kiểm |
| S_off | Wrapper chính thức, chỉ dùng trong chẩn đoán riêng |
| EXACT / T8 | Engine FP32 chuẩn / đánh giá GPU chưa được chấp nhận |
| M1 / M2 / M3 | Kiểm tai máy / taxonomy / báo cáo mentor |
| W2 / W3 / W4 / W5 | Nhãn và attribution / metric / tổng hợp nhóm / lặp trên TRAIN |
| O00 / OFAT / joint | Cấu hình gốc / đổi một yếu tố / đổi nhiều yếu tố |
| F8 | Chấp thuận của nhóm cho một lần đánh giá phương pháp đã khóa trên TEST |

Qwen thử nhỏ có 0/80 JSON hợp lệ. ASR có 164/200 bản ghi CER hợp lệ và 36 bản bị giới hạn; không đủ điều kiện chạy đủ 40 nguồn. Hai nhánh này đóng, không thiết kế lại trước báo cáo. E9 v1 có AUC 1,0 nhưng false alarm trên harmless Cv là 29,5%; chưa đủ independent-family agreement. Không coi các số này là adoption.

Rule taxonomy khóa trước: ưu tiên giọng robot nếu được xác nhận, thêm tối đa hai nhóm có prevalence ≥ 15%; ít nhất một nhóm đạt trên no-vocal. Chỉ dùng mức 10% theo fallback đã đăng ký và gắn cờ relaxed; không đủ thì báo ít hơn ba nhóm. Không dùng TEST để sửa rule hoặc chọn phương pháp.

[Protocol](MACHINE_LISTENING_PROTOCOL_v2.md), [bảng validation](MACHINE_LISTENING_VALIDATION.md), [giả thuyết đã khóa](HYPOTHESES.md).

\newpage

# Phụ lục B. Bằng chứng kỹ thuật và kết quả kế thừa

**Evaluator:** pinned CPU FP32, common support 1.320.960 frames; loại 2.040 frames padding đuôi. Giữ nguyên preprocessing và model hashes. Scalar bootstrap 10.000, FAD bootstrap 2.000, seed 20261116; CI95% mô tả theo nguồn, không tự là kiểm định chọn method.

**Phase A:** đủ 3.968 timing rows, 62 cấu hình × 64 nguồn. Thời gian giữ cả lazy VAE load, export/load báo riêng. Chưa kết luận speedup nhân quả từ các phiên này. O00 là reference; allocation p00 là J20. Bốn waveform timing-pilot được reuse theo source/parameter/hash, không inference lại. Joint đã phân tích gồm J01/J02/J09/J11/J16/J20/J34/J39. O00 đã phân tích đủ 64 nguồn trên CPU; fANOVA pending. [Số và khoảng tin cậy cấu hình gốc](../../outputs/v25/jobs/a-analysis-o00-j34-r1/collected/a-analysis/O00.json).

**OFAT bổ sung:** O15 giảm precision ở cả hai mô-đun: ΔFAD +0,146154 [0,112045; 0,183778], bác bỏ H-A5 theo tolerance FAD 0,002; bốn CI metric còn lại chứa 0. O16 thay prompt: ΔPQ −0,001461 [−0,002874; −0,000146], ΔViSQOL −0,001422 [−0,003040; −0,000026]. Đây là chênh lệch nhỏ, CI95 mô tả/chưa chỉnh multiplicity; H-A4 về prompt vẫn INCONCLUSIVE vì thiếu tai hợp lệ. Không suy thứ hạng importance hoặc chọn cấu hình. [Batch đã kiểm hash](../../outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/result.json).

**Batch tiếp theo:** O17/O18/O20 đã đủ 64 nguồn; tổng 28 cấu hình đã phân tích. H-A7 NOT_CONFIRMED trên 8/8 nguồn: endpoint |20 log10(RMS S / RMS C)|, contrast chuẩn hóa trừ O00, seed floor đúng tập con bằng 0. O20/O21 đều tăng độ lệch, không phải bằng chứng giảm âm lượng có dấu. H-A5 giữ FALSIFIED từ batch trước. [Endpoint và CI đã kiểm](../../outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json).

**Compute:** người dùng đã bỏ trần quota dự án và trần theo pilot/session. Số 31,186251956944446 giờ là reservation lịch sử bảo thủ của Phase A, không còn là trần và không phải thời gian thực đã dùng. Vẫn đọc quota thật trước GPU, tối đa 2 GPU và 5 CPU/account; audio/model không tải về Mac.

**K1 đã đóng:** official wrapper trừ baseline ở đuôi: PQ −0,2931 [−0,4689; −0,1402], ViSQOL −0,1660 [−0,2269; −0,1127]. Sửa wrapper không phải gain mới trên baseline. Kết luận tương đương chưa đạt; proxy dài không phải bằng chứng trên bài nhạc dài liên tục. [K1](K1_SKIPCHUNK.md).

**Các pilot kế thừa đều KILL:** M02/M03/M05 không thắng đầy đủ frontier khóa trước. M02 ΔViSQOL +0,0009305 với CI99,1667% [+0,0002766; +0,0018009], nhưng ΔFAD +0,04438 [0,02550; 0,06687] vượt margin +0,02. Không chạy lại bằng tuning trên 24 nguồn dev đã xem. [Pilot evidence](PILOTS.md).

**W5 tạm đóng:** 154 nguồn có domain labels; input fixtures 13/13 và cluster fixtures 11/11 PASS. Đây là acceptance kỹ thuật, chưa phải replication detector. Chỉ collect các job đã chạy; không mở gói mới trước báo cáo cuối. Mười nguồn reserve vẫn đóng.

[Registry](../../outputs/v25/RUN_REGISTRY.index.json), [Phase A](HYPERPARAM_IMPORTANCE.md), [learn R1](learn/R1.md). Nguồn thống kê: [FAD và sample-size bias](https://arxiv.org/abs/2311.01616), [SAMPL](https://equator-network.org/reporting-guidelines/sampl/SAMPL-Guidelines-6-27-13.pdf).

\newpage

# Phụ lục C. Ví dụ và timestamp — chưa có nhãn lỗi

Sáu ví dụ được khóa bằng metadata trước W2, một từ mỗi input group, vocal/no-vocal luân phiên. Không chọn bằng metric gain hoặc detector score. [Manifest chọn mẫu](../../outputs/v25/cohorts/r1_examples6.json).

| Item ID | Input group | Domain | Timestamp cho hình |
|---|---|---|---|
| 1202963_deg3 | Amplitude-single | vocal | 0–10 / 10–20 / 20–29,954s |
| 1487888_deg1 | Dynamics-single | no_vocal | như trên |
| 110188_deg2 | EQ-single | vocal | như trên |
| 2011212_deg6 | Multi | no_vocal | như trên |
| 1907222_deg4 | Reverb-single | vocal | như trên |
| 1990977_deg3 | Stereo-single | no_vocal | như trên |

**Đã kiểm:** sáu spectrogram đã chạy trên Kaggle, collect/hash/register; đủ C/X/V/Cv/S với cùng thang và common support. Hình không tự là detector; không gán robotic/reverb/muted bằng quan sát phổ. Bản PDF dùng JPEG để giới hạn dung lượng; PNG gốc và SHA nằm trong manifest r1-examples-r1. Nhận xét lỗi và localization chỉ thêm khi tai hợp lệ cho kết quả.

Script: `scripts/v25/r1_examples_worker.py`; Hann2048/hop512, power trung bình hai kênh, fixed color range −100..0dB re1.0, 0..16kHz. Các mốc thời gian là vùng xem trước đã khóa, chưa phải thời điểm lỗi được xác nhận. Audio giữ private trên Kaggle; không có lượt nghe của nghiên cứu này.

\newpage

## Spectrogram examples 1–2

![1202963_deg3 · Amplitude-single · vocal; descriptive, no artifact label.](figures/r1_examples/1202963_deg3.jpg){width=100%}

![1487888_deg1 · Dynamics-single · no_vocal; descriptive, no artifact label.](figures/r1_examples/1487888_deg1.jpg){width=100%}


\newpage

## Spectrogram examples 3–4

![110188_deg2 · EQ-single · vocal; descriptive, no artifact label.](figures/r1_examples/110188_deg2.jpg){width=100%}

![2011212_deg6 · Multi · no_vocal; descriptive, no artifact label.](figures/r1_examples/2011212_deg6.jpg){width=100%}


\newpage

## Spectrogram examples 5–6

![1907222_deg4 · Reverb-single · vocal; descriptive, no artifact label.](figures/r1_examples/1907222_deg4.jpg){width=100%}

![1990977_deg3 · Stereo-single · no_vocal; descriptive, no artifact label.](figures/r1_examples/1990977_deg3.jpg){width=100%}

\newpage

# Phụ lục D. Phần còn thiếu và đường tiếp theo

| Phần việc | Điều kiện hoàn tất / fallback |
|---|---|
| Kiểm tai máy | Chốt 17/11 23:59 VN, giữ nguyên gates; không thêm family/version |
| Nhãn, sheet và taxonomy | Chỉ dùng ears adopted tại freeze; thiếu điều kiện giữ present = NA |
| Metric 192 nguồn | Đã hoàn tất: 192 nguồn, 16 repeats; bảng toàn panel ở phần 4, bảng theo nhóm lỗi chờ nhãn hợp lệ |
| OFAT và seed floor | Đủ paired source, seed 0–4; báo hiệu ứng so với floor |
| fANOVA/PED-ANOVA | Chỉ chạy nếu đủ 40/40 joint trước 19/11 18:00 VN |
| Báo cáo cuối | Phần chính ≤ 8 trang; mọi gap có lý do và lịch; hạn cứng 20/11 23:59 VN |
| Công việc sau báo cáo | W5 và paper track; không mở trước khi giao báo cáo |

Sau báo cáo mới phát triển các giả thuyết có training trên TRAIN mới, dựa trên bài học từ ba pilot bị loại và codec bottleneck. Tiêu chí, endpoint, non-inferiority và split khóa trước launch. Mục tiêu planning: một pilot WIN trước 30/11; sau đó replication, scale-up và bản thảo. Chưa có WIN, G1–G3 hoặc FREEZE.

F8 hiện trống: không chạy Phase T. Chưa có phê duyệt thì hoàn tất phần TRAIN và bản thảo với test tables pending. Không submit, publish, đổi sharing hoặc liên lạc upstream.

Đánh giá bằng người nghe là phần việc tương lai của nhóm, không thực hiện trong phiên này. Bản nháp không thay thế bằng chứng khoa học và chưa đóng M3.
