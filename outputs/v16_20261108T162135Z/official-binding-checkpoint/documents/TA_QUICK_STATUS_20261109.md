# Bản nói ngắn với TA — sáng 09/11/2026

Trạng thái lúc 06:20 VN. Đây là cập nhật riêng; phụ lục D1 gồm Markdown và PDF 4 trang đã giao vẫn được giữ nguyên. Chưa phải Final Z.

**Nhóm đã chạy lại checkpoint SonicMaster trên 1.400 clip official-test, tương ứng 200 nguồn × 7 dạng suy giảm. Chưa huấn luyện lại từ đầu và chưa tái lập toàn bộ paper. B1 là hướng cải tiến đang chuẩn bị kiểm nghiệm; hiện chưa có kết quả B1 để so thắng với SonicMaster.**

| Chỉ số All | Paper | Tái lập run1400, CI 95% |
|---|---:|---:|
| KL ×1000, thấp tốt | 0.888 | 0.8868 [0.8247, 0.9504] |
| mel-SSIM, cao tốt | 0.609 | 0.6114 [0.6028, 0.6202] |
| Audiobox PQ, cao tốt | 7.705 | 7.6938 [7.6210, 7.7620] |
| FAD-CLAP, thấp tốt | 0.073 | 0.109114; chưa khớp paper |

CI của ba chỉ số đầu dùng 1.000 bootstrap theo nguồn, giữ các biến thể cùng nguồn. Số gần nhau chưa chứng minh tương đương; PQ là dự đoán mô hình, chưa phải điểm người nghe. FAD chưa có CI đã hiệu chỉnh đáng tin cậy; phép ngoại suy theo cỡ mẫu không giải thích được khoảng cách với paper.

**Phát hiện dẫn tới B1:** riêng vòng mã hóa–giải mã VAE làm mel-SSIM giảm 0.2318 [−0.2407, −0.2235]; bước SonicMaster phục hồi 0.0638 [0.0598, 0.0681] so với VAE. Đây là phân rã kết quả baseline, chưa chứng minh B1 lấy lại được phần mất đó. B1 dự kiến dùng tỉ lệ phổ SonicMaster/VAE để chuyển phần chỉnh sửa sang input.

**Phần đã sẵn sàng:** 5.600 WAV test đã kiểm hash; 64 nguồn validation có 256 WAV, không trùng nguồn test; 98 cặp trùng giữa GPU và Mac đã đối chiếu. Hai công thức clipping cho cùng giá trị khi chấm cùng WAV và cùng điều kiện. Đã đọc 15 nguồn toàn văn mới; đánh giá hướng B1 vẫn 14/21, dưới chốt 15/21 về độ sẵn sàng của hướng nghiên cứu.

**Vì sao chưa chấm B1:** 387/1.400 mẫu bị cờ lag trong khi protocol cho phép tối đa 14; kiểm khớp bộ chấm còn 139 phép KL và 4/150 phép PQ không đạt ngưỡng tương đối 1e-6. Sai khác PQ lớn nhất là 8.583e-6; KL×1000 lớn nhất 0.0001834631. Mức lệch nhỏ không tự cho phép bỏ chốt đã khóa. Bản đề xuất sửa protocol đã ghi rõ phạm vi và đang chờ quyết định; chưa áp dụng.

**Tiến độ phần mềm:** bộ nối dữ liệu qua 42/42 kiểm tra metadata và chặn đúng trước khi đọc audio/chạy mô hình khi các chốt còn FAIL. Đây không phải 42 thí nghiệm, không phải trial chọn tham số và không phải kết quả B1. Bộ chạy thực nghiệm với đầy đủ danh tính dữ liệu đang được nối tiếp.

**Việc tiếp theo:** giữ nguyên công thức B1-0/B1-C và các comparator, giải quyết chốt hoặc có sửa protocol được duyệt trước khi chạy; chọn tham số chỉ trên official-val; commit cấu hình đóng băng trước một lần chấm test. Val64 hiện chỉ bao phủ single EQ/Dynamics nên không đủ để học mọi route. P1-full329 chỉ là phân tích thăm dò trên official-test. Chưa có dữ liệu nghe B1; người dùng tự tuyển người nghe.

Nguồn: [phụ lục D1](TA_ADDENDUM_DIRECTION_B.md), [Step 0](B1_STEP0_CHECKS.md), [PQ audit](PQ_PREPROCESSING_AUDIT.md), [bản sửa đang chờ](PROPOSED_GATE_AMENDMENT.md), [bổ sung PQ](PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md), [kiểm metadata](../../outputs/v16_20261108T162135Z/official-plan-binding-audit/result.json).
