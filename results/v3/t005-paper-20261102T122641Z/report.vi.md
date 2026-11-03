# Phục hồi và tách nguồn âm nhạc qua phân tích thăm dò

## Tóm tắt
Mọi số liệu trong báo cáo là hồi cứu và thăm dò (retrospective exploratory). Chênh lệch SI-SDR full trừ base trung bình trên validation là -1.300534 dB với 12 clip, CI bootstrap [-3.376411, 0.017283] dB và p hiệu chỉnh Holm 1.000000. Pilot test đã được xem có trung bình 0.135995 dB với 8 clip, CI [0.055504, 0.245294] dB và p Holm 0.656250. Có 4/12 clip validation có chênh lệch quan sát dương. Các khoảng dùng nhóm proxy chưa xác minh bài hát. Nghiên cứu underpowered; xác nhận vẫn BLOCKED. Báo cáo này không chạy suy luận test mới.

## Câu hỏi và phạm vi
Nhóm nghiên cứu khảo sát chênh lệch quan sát được giữa tách nguồn có phục hồi và tách nguồn đơn thuần. Pilot được xem trước đăng ký giao thức. Điểm test cũ chỉ là bằng chứng lịch sử thăm dò, không dùng để chọn gate, tham số, ngưỡng hay cohort xác nhận. Các kết quả không chứng minh tác động phổ quát trên quần thể bài hát.

## Phương pháp và giả thuyết
Base là tách nguồn; full là denoise trước tách nguồn rồi neural dereverb. Số liệu lấy từ CSV điểm đã bảo toàn và bảng phân tích hồi cứu đã lưu. Seed bootstrap 203 và 10000 lần lấy mẫu lại kế thừa phân tích đó, không chọn mới. CI percentile chưa hiệu chỉnh; p dùng family Holm hồi cứu gốc. Nhãn clip và hash target không chứng minh danh tính bài hát. Đây không phải family endpoint xác nhận theo bài của giao thức mới.
Các giả thuyết về phục hồi, ngưỡng hiệu quả thực tiễn và gate chưa được đánh giá xác nhận; giữ nguyên quy tắc đăng ký. Chưa có cohort hợp lệ được khóa, power đo trên bài thật hoặc gate nghiên cứu. CI chứa không thì không phân biệt được; CI không chứa không ở phân tích proxy thăm dò vẫn không xác nhận giả thuyết.

## Kết quả thăm dò
Có 4 trong 12 clip validation và 7 trong 8 clip pilot test có chênh lệch full trừ base dương. Đây là clip, không phải số bài độc lập. Mọi ô của bảng sau là hồi cứu thăm dò; đơn vị chênh lệch là dB SI-SDR.

| Split và điều kiện | Clip | Trung bình | CI dưới | CI trên | p Holm |
|---|---|---|---|---|---|
| Validation ALL | 12 | -1.300534 | -3.376411 | 0.017283 | 1.000000 |
| Validation DT0 | 4 | -3.098615 | -8.585760 | 0.071088 | 1.000000 |
| Validation DT4 | 4 | 0.018712 | -0.006732 | 0.044156 | 1.000000 |
| Validation DT6 | 4 | -0.821700 | -1.606681 | -0.036719 | 1.000000 |
| Test ALL | 8 | 0.135995 | 0.055504 | 0.245294 | 0.656250 |
| Test non-blind | 4 | 0.178211 | 0.039558 | 0.374437 | 1.000000 |
| Test streaming | 4 | 0.093779 | 0.032708 | 0.150407 | 1.000000 |

Trung bình validation khi loại từng nhóm proxy nằm trong [-1.747729, -0.234139] dB. Đây không phải phân tích loại từng bài hát đã xác minh.
Các ablation đảo thứ tự đã lưu dưới đây cũng là validation thăm dò. Bảng chỉ mô tả trung bình; không hỗ trợ kết luận suy diễn về chiều tác động.

| Contrast | Clip | Chênh lệch trung bình dB |
|---|---|---|
| Denoise sau trừ trước tách nguồn | 12 | -0.011322 |
| Dereverb trước trừ sau tách nguồn | 12 | 0.105257 |
| Full đảo trừ full chuẩn | 12 | 0.093641 |

## Phân tích thất bại và control
Clip validation lịch sử 215_DT0 có chênh lệch full trừ base -11.445084 dB. Giữ nguyên waveform và điểm của ca này. Quan sát riêng lẻ không xác định cơ chế âm học.
Trong demo cũ, keyboards có RMS -102.309422 dBFS và peak 0.0001263186; kiểm tra không im lặng đã FAIL. Trong control validation thăm dò riêng có reference hoạt động, tách keyboards trực tiếp cho RMS -23.467943 dBFS và SI-SDR -5.242081 dB; denoise rồi tách cho RMS -23.476236 dBFS và SI-SDR -5.233779 dB. Control không xác minh độ đúng hay sự hiện diện keyboards trong demo thiếu reference.

## Hạn chế
Mẫu gồm 12 clip validation và 8 clip pilot test đã xem. Mẫu nhỏ và underpowered; chưa xác lập power cho nghiên cứu xác nhận. Song ID chưa xác minh nên chưa biết tính độc lập và trùng bài giữa split. Chỉ dùng checkpoint pretrained, không huấn luyện. Pilot và ablation control đã lưu chỉ chạy CPU; notebook GPU chưa chạy. Lưới nhiễu và vang tổng hợp dự kiến chưa chạy trên cohort nghiên cứu; suy hao tổng hợp không chứng minh hành vi trên ghi âm thật. Chưa có nghiên cứu nghe. Contamination từ pretraining chưa giải quyết; chưa loại trừ trùng bài với dữ liệu huấn luyện checkpoint. License và danh tính cohort chưa giải quyết; các khóa cohort, power, gate, metric và device chưa đủ để mở xác nhận.

## Kết luận và tái lập
Trung bình validation âm và pilot test dương vẫn là quan sát thăm dò. Xác nhận còn BLOCKED; nghiên cứu CHƯA DONE. Lệnh dựng báo cáo chỉ đọc CSV và sinh tài liệu, không huấn luyện, suy luận, tiêu thụ receipt test hay tạo thời gian chưa đo.
Mỗi token số và nhãn dataset chứa chữ số truy tới một dòng và cột CSV. Ledger provenance ghi hash nguồn, selector, lệnh tạo và vị trí ký tự; Word và LaTeX dùng chung registry. Báo cáo cũ giữ nguyên; mỗi báo cáo mới nằm trong thư mục run độc quyền. Kiểm build xuất bản và phản biện vẫn là yêu cầu riêng.
