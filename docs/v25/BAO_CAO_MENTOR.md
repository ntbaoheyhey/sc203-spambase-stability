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

**Trả lời hiện tại:** chưa xác nhận được ba nhóm lỗi, gồm giọng robot. Mười phép kiểm đã tổng hợp đủ 40 nguồn có giọng hát, nhưng chưa có hai bộ phát hiện độc lập cùng đạt chuẩn cho một loại lỗi. Kiểm chứng riêng trên nhạc không lời còn thiếu. Chưa xác nhận không có nghĩa là “không có lỗi”.

**Tóm tắt giới hạn bắt buộc:** Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.

**Chưa có cặp bộ phát hiện được chấp nhận.** Nghiên cứu không thực hiện nghe bằng người.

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

**Các con số đã kiểm:** một số bộ phát hiện riêng lẻ đạt chuẩn nhưng thiếu xác nhận độc lập. Với méo xung/nhiễu, cả hai AUC trên nền qua codec đều bằng 1,0; tai chính vẫn bị loại vì báo sai 18,5% trên đối chứng vô hại, vượt giới hạn 10%. Không dùng AUC tốt để bỏ qua cổng báo sai.

**Mốc chốt:** 17/11 23:59 giờ Việt Nam; chỉ lượt còn chạy được lùi đến 18/11 11:59. Thiếu kiểm chứng thì giữ “chưa xác nhận”, không hạ tiêu chí. [Bằng chứng kiểm chứng](MACHINE_LISTENING_VALIDATION.md).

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

**Trả lời:** chưa có nhãn hiện diện đủ chuẩn để tính tỷ lệ từng lỗi. Tuy vậy, các đối chứng đã cho thấy phần chênh lệch còn lại ngoài bộ mã hóa–giải mã. SonicMaster thấp hơn bản sạch qua codec về ViSQOL ở năm trong sáu nhóm; khoảng cách lớn nhất ở nhiều suy giảm kết hợp và âm vang.

| Nhóm đầu vào (32 nguồn/nhóm) | SonicMaster trừ bản sạch qua codec: ViSQOL [CI95] |
|---|---|
| Biên độ | −0,144 [−0,231; −0,077] |
| Dải động | −0,060 [−0,098; −0,027] |
| Cân bằng tần số | −0,087 [−0,143; −0,039] |
| Nhiều suy giảm kết hợp | −0,290 [−0,407; −0,187] |
| Âm vang | −0,261 [−0,307; −0,216] |
| Không gian stereo | 0,045 [0,023; 0,068] |

*Bảng quy nguồn mô tả bằng các đối chứng, chưa phải tỷ lệ lỗi do bộ sinh. Error labels are automatic. The detectors were validated only on synthetic artifacts injected into TRAIN audio; they are not validated against human listeners.*

**Cách đọc:** đầu vào suy giảm so với bản sạch mô tả lỗi đầu vào; bản sạch qua codec cho mốc tổn thất codec. Bản chỉ mã hóa–giải mã của đầu vào bổ sung tương tác giữa codec và suy giảm. SonicMaster trừ bản sạch qua codec mô tả khoảng cách sau bộ sinh. Đối chứng này không chứng minh riêng một cơ chế hoặc một nhãn lỗi.

**Đã kiểm:** mỗi nguồn có năm phiên bản audio; 960 định danh phần giọng hát/nhạc cụ khớp đúng nguồn. Nhóm stereo là trường hợp duy nhất SonicMaster đạt mức mốc codec theo metric mono; xem phần 4. “Mốc codec” ở đây là đối chứng thực nghiệm, không phải cận trên toán học.

**Giới hạn:** bảng theo từng mẫu sẽ giữ “chưa xác định” nếu không có cặp bộ phát hiện đạt chuẩn. Không có đầu ra của wrapper chính thức cho cả panel, nên phần quy lỗi cho cách chia/ghép đoạn cũng chưa xác định. CI95 mô tả theo nguồn, chưa chỉnh đa so sánh; bộ kiểm tra chỉ dùng mô tả, không chọn phương pháp.

[Quy tắc nhãn và nguồn gây lỗi](MACHINE_LISTENING_PROTOCOL_v2.md); [bảng đối chứng và artifact gốc](W3_METRICS.md).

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

**Nhóm stereo là ngoại lệ cần đọc bằng đúng metric.** SonicMaster tốt hơn bản chỉ mã hóa–giải mã về cả năm metric trên toàn panel và năm trong sáu nhóm đầu vào. Trong 32 nguồn stereo, chênh lệch Mel-SSIM là −0,047 [−0,051; −0,043], ViSQOL −0,149 [−0,172; −0,129] và KL × 1.000 0,145 [0,117; 0,175].

**Metric chính để mô tả nhóm này là sai số stereo:** trị tuyệt đối của tỷ số năng lượng Side/Mid trừ tỷ số của bản sạch, dùng hàm chính thức của SonicMaster. Sai số trung bình ở đầu vào là 0,492, ở bản chỉ mã hóa–giải mã là 0,492, ở SonicMaster là 0,143 và ở bản sạch qua codec là 0,010. SonicMaster trừ bản chỉ mã hóa–giải mã: −0,348 [−0,402; −0,299]; sai số thấp hơn là tốt hơn. Kiểm đếm trên Kaggle xác nhận giảm sai số ở 32/32 nguồn, gồm 16/16 có giọng hát và 16/16 không có giọng hát.

**Vì sao metric thông thường cho chiều ngược lại?** Mel-SSIM và KL dùng tín hiệu mono trộn hai kênh; CLAP phía sau FAD cũng dùng mono. ViSQOL và PQ có cùng giới hạn trong dữ liệu: đầu vào hỏng stereo vẫn gần bản sạch (Mel-SSIM 1,000; KL 0,000; ViSQOL 4,732; FAD 0,025). Các metric này không đo được việc khôi phục không gian stereo. SonicMaster vẫn sửa thuộc tính stereo, đồng thời mang chi phí tái tạo của codec; phần chi phí này lộ rõ khi đầu vào đã gần hoàn hảo ở mono. ViSQOL của SonicMaster trừ bản sạch qua codec là 0,045 [0,023; 0,068], tức ở mức mốc codec trong nhóm này.

**Giả thuyết chưa kiểm:** đầu vào bị thu hẹp stereo có thể khiến codec dành nhiều năng lực cho Mid, nên bản chỉ mã hóa–giải mã đạt ViSQOL 4,165, cao hơn bản sạch qua codec 3,971. Cần kiểm tỷ số Side/Mid có dấu trên nguồn huấn luyện sau báo cáo; chưa dùng giả thuyết này để chọn cách sửa.

Đây là mô tả của nhóm đầu vào đã khóa, không phải nhóm lỗi được xác nhận. [Số liệu, định nghĩa và nguồn mã](W3_METRICS.md). Kiểm thực thi: 16 repeats, 2.960 giá trị giống hệt; FAD dùng công thức tham chiếu đã khóa.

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

**Trả lời:** đã phân tích năm seed và mười sáu phép đổi một yếu tố trên cùng 64 nguồn. Dùng FP16 cho bộ mã hóa–giải mã làm FAD tăng vượt ngưỡng đã khóa. Chuẩn hóa đầu vào không giảm độ lệch RMS trên tám nguồn clip được chỉ định trước. Chưa đủ dữ liệu để xếp hạng importance.

| Yêu cầu | Đã kiểm | Bước còn lại |
|---|---|---|
| Nhật ký từng lượt chạy | 52,136 hàng trong 10 CSV; có manifest, tham số và hash | Snapshot 17/11/2026 09:45 VN |
| Suy luận cho khảo sát siêu tham số | Đủ 62 cấu hình × 64 nguồn huấn luyện | Chấm CPU cho các đầu ra còn lại |
| Thời gian theo cấu hình | [Đủ 62/62 cấu hình, 3.968 bản ghi](HYPERPARAM_IMPORTANCE.md) | Không suy thời gian phiên từ độ trễ từng mẫu |
| Thay đổi một yếu tố | Gốc + 4 seed + 16 phép đổi một yếu tố đã phân tích | Một cấu hình còn thiếu phân tích |
| Tương tác nhiều yếu tố | 11/40 cấu hình thay đổi đồng thời nhiều yếu tố đã phân tích đủ nguồn | Chỉ chạy fANOVA/PED-ANOVA nếu đủ 40/40 trước hạn |
| Hội nghị đích | ICML 2027, hạng A*, lịch đã đối soát | Chưa kết luận đóng góp hiện tại đủ tính mới |

**Cấu hình gốc trên 64 nguồn huấn luyện:** PQ 7,869 [7,734; 7,985], ViSQOL 3,917 [3,858; 3,972], FAD 0,321 [0,313; 0,376]; ngoặc vuông là khoảng tin cậy 95%. Đây không phải kết quả của bộ 192 mẫu.

**Thời gian cấu hình gốc:** 5,775 giây/mẫu [5,723; 5,827], CI95 theo nguồn. Đây là thời gian engine, chưa gồm đọc/ghi và xếp hàng; không phải thông lượng cả phiên.

**Hiệu ứng đã kiểm:** guidance là yếu tố có thay đổi lớn nhất trong các phép đổi một yếu tố hiện có: mức 4,5 làm PQ giảm 0,634 [0,454; 0,830] và ViSQOL giảm 0,696 [0,549; 0,853]. Số bước từ 5 đến 100 chỉ thay đổi rất nhỏ các metric. FP16 cho codec làm FAD tăng 0,146 [0,112; 0,184]; bốn metric còn lại chưa có chênh lệch rõ, không kết luận tương đương. Chuẩn hóa đầu vào làm xấu PQ, ViSQOL, Mel-SSIM và FAD. Đây là các contrast trên nguồn huấn luyện, chưa phải importance từ tương tác. [Đủ số và CI](HYPERPARAM_IMPORTANCE.md).

**Chuẩn hóa biên độ:** trên đủ 8/8 nguồn clip, độ lệch tuyệt đối RMS so với bản sạch tăng thêm 7,46 dB [6,69; 8,30] khi chuẩn hóa đỉnh −1 dBFS và 15,36 dB [9,97; 20,65] khi chuẩn hóa −14 LUFS. Không đạt dự đoán giảm độ lệch. CI95 mô tả, chưa chỉnh đa so sánh; không suy rộng ngoài tám nguồn này.

**Seed không tạo nhiễu mới trong cách triển khai này.** Euler bắt đầu từ latent đã mã hóa (VAE mode), không lấy latent ngẫu nhiên. Kiểm bytes mẫu xác nhận audio giống hệt ở 60/60 nguồn đủ năm seed; 64/64 nguồn giống nhau với seed 1–4. Seed floor làm tròn bằng 0, **không phải ước lượng nhiễu**; độ bất định dùng **CI bootstrap theo nguồn**. Raw PQ/FAD vẫn giữ khoảng 1,49e-8/1,70e-9, không sửa thành đúng 0. Bốn baseline ở tài khoản khác chưa được kiểm trực tiếp đủ năm seed; xem phụ lục.

**Mốc chốt:** điểm siêu tham số lúc **19/11, 18:00**; phân nhóm lỗi lúc **19/11, 23:59**; báo cáo cuối chậm nhất **20/11, 23:59**, đều giờ Việt Nam. Phần đến muộn được ghi trong phụ lục bổ sung có ngày, không sửa âm thầm bản đã chốt.

**Kế hoạch nộp bài, chưa phải quyết định nộp:** lịch ICML đã đối soát ngày 16/11 là abstract 14/01/2027, bài đầy đủ 22/01/2027, hạn AoE; phần chính 8 trang. Cần có kết quả phương pháp và đối chứng đủ mạnh trước khi đánh giá mức phù hợp. [Bảng venue và nguồn chính thức](VENUE_CHECK.md).

**Việc nhóm cần làm:** đọc bản cuối và các giới hạn trước buổi mentor; bản này vẫn là nháp.

\newpage

# Phụ lục A. Kiểm chứng bộ phát hiện và thuật ngữ

**Trạng thái:** E1–E9 đã có aggregate đủ 40 nguồn TRAIN; không có cặp adopted. E1–E4 không đạt AUC cần thiết; E5 primary có harmless Cv FA 18,5% nên fail dù ViSQOL đạt. E6 primary có harmless Cv FA 11% nên fail. E7/E8/E9 primary đạt, second-ear Cv AUC lần lượt 0,5000/0,4894/0,8163; riêng E7 còn không thể dùng mono ViSQOL làm xác nhận spatial. E2m đủ 40 nguồn, primary đạt, second-ear Cv AUC 0,6181 fail. Không có validation trên no-vocal; present = NA. Bốn lỗi đóng gói aggregate đã sửa bằng bảo toàn bytes, không đổi thống kê hoặc gate. Mốc freeze vẫn là 17/11 23:59 VN; không cần gia hạn union.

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

**Evaluator:** pinned CPU FP32, common support 1.320.960 frames; loại 2.040 frames padding đuôi. Giữ nguyên preprocessing và model hashes. Scalar bootstrap 10.000, FAD bootstrap 2.000. Panel dùng seed scalar 20261116 và FAD 20261117; Phase A dùng lần lượt 20261118 và 20261119. CI95% mô tả theo nguồn, không tự là kiểm định chọn method.

**Phase A:** đủ 3.968 timing rows, 62 cấu hình × 64 nguồn. Thời gian giữ cả lazy VAE load, export/load báo riêng. Chưa kết luận speedup nhân quả từ các phiên này. O00 là reference; allocation p00 là J20. Bốn waveform timing-pilot được reuse theo source/parameter/hash, không inference lại. Đã phân tích 11/40 joint; batch O05/J06/J13/J19 đã hoàn tất, đưa tổng lên 32 cấu hình. Batch 16 joint dừng ở kiểm tra parity FAD sau sáu summary; chưa tính batch ERROR là kết quả cuối. O00 đã phân tích đủ 64 nguồn trên CPU; fANOVA pending. [Số và khoảng tin cậy cấu hình gốc](../../outputs/v25/jobs/a-analysis-o00-j34-r1/collected/a-analysis/O00.json).

**OFAT bổ sung:** O15 giảm precision ở cả hai mô-đun: ΔFAD +0,146154 [0,112045; 0,183778], bác bỏ H-A5 theo tolerance FAD 0,002; bốn CI metric còn lại chứa 0. O16 thay prompt: ΔPQ −0,001461 [−0,002874; −0,000146], ΔViSQOL −0,001422 [−0,003040; −0,000026]. Đây là chênh lệch nhỏ, CI95 mô tả/chưa chỉnh multiplicity; H-A4 về prompt vẫn INCONCLUSIVE vì thiếu tai hợp lệ. Không suy thứ hạng importance hoặc chọn cấu hình. [Batch đã kiểm hash](../../outputs/v25/jobs/a-ofat-ofat-next2-r1/collected/a-ofat/result.json).

**Chuẩn hóa đầu vào:** H-A7 NOT_CONFIRMED trên 8/8 nguồn: endpoint |20 log10(RMS S / RMS C)|, contrast chuẩn hóa trừ O00, seed floor đúng tập con bằng 0. O20/O21 đều tăng độ lệch, không phải bằng chứng giảm âm lượng có dấu. H-A5 giữ FALSIFIED; batch thiếu cấu hình không xóa verdict đã đo. [Endpoint và CI đã kiểm](../../outputs/v25/jobs/a-ofat-ofat-next4-r1/collected/a-ofat/hypotheses.json).

**Kiểm bytes seed:** 316 WAV đã có được kiểm trên Kaggle; 60 nguồn đủ năm seed và 64 nguồn đủ seed 1–4 đều có bytes fmt/data giống hệt. SHA container khác ở cả 64 nguồn; chunk khác là PEAK, chứa metadata timestamp. Ba fixture RIFF đạt; không inference/chấm metric lại. Bốn O00 pilot ở owner khác ngoài phạm vi đối chiếu năm seed. [Kết quả hash mẫu](../../outputs/v25/jobs/a-analysis-seed-bytes-r1/collected/a-seed-bytes/result.json).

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
