# Bản nói ngắn với TA — sáng 09/11/2026

Cập nhật sau 07:00 VN; số hoàn tất chính xác xem handoff hiện hành. Đây là cập nhật riêng; phụ lục D1 gồm Markdown và PDF 4 trang đã giao vẫn được giữ nguyên. Chưa phải Final Z.

**Nhóm đã chạy lại checkpoint SonicMaster trên 1.400 clip official-test, tương ứng 200 nguồn × 7 dạng suy giảm. Chưa huấn luyện lại từ đầu và chưa tái lập toàn bộ paper. B1 đã bắt đầu chạy thật theo protocol sửa đổi được duyệt; chưa đủ 1.400 mẫu để kết luận có vượt SonicMaster hay không.**

| Chỉ số All | Paper | Tái lập run1400, CI 95% |
|---|---:|---:|
| KL ×1000, thấp tốt | 0.888 | 0.8868 [0.8247, 0.9504] |
| mel-SSIM, cao tốt | 0.609 | 0.6114 [0.6028, 0.6202] |
| Audiobox PQ, cao tốt | 7.705 | 7.6938 [7.6210, 7.7620] |
| FAD-CLAP, thấp tốt | 0.073 | 0.109114; chưa khớp paper |

CI của ba chỉ số đầu dùng 1.000 bootstrap theo nguồn, giữ các biến thể cùng nguồn. Số gần nhau chưa chứng minh tương đương; PQ là dự đoán mô hình, chưa phải điểm người nghe. FAD chưa có CI đã hiệu chỉnh đáng tin cậy; phép ngoại suy theo cỡ mẫu không giải thích được khoảng cách với paper.

**Phát hiện dẫn tới B1:** riêng vòng mã hóa–giải mã VAE làm mel-SSIM giảm 0.2318 [−0.2407, −0.2235]; bước SonicMaster phục hồi 0.0638 [0.0598, 0.0681] so với VAE. Đây là phân rã kết quả baseline, chưa chứng minh B1 lấy lại được phần mất đó. B1 dự kiến dùng tỉ lệ phổ SonicMaster/VAE để chuyển phần chỉnh sửa sang input.

**Phần đã sẵn sàng:** 5.600 WAV test đã kiểm hash; 64 nguồn validation có 256 WAV, không trùng nguồn test; 98 cặp trùng giữa GPU và Mac đã đối chiếu. Hai công thức clipping cho cùng giá trị khi chấm cùng WAV và cùng điều kiện. Đã đọc 15 nguồn toàn văn mới; đánh giá hướng B1 vẫn 14/21, dưới chốt 15/21 về độ sẵn sàng của hướng nghiên cứu.

**B1 đang chạy:** ít nhất 78/1.400 mẫu đã lưu kết quả tại checkpoint này. Cả B1-0/B1-C và các đối chứng dùng cùng môi trường chấm cố định. Người dùng đã duyệt protocol sửa đổi; 387 cờ lag, 139 sai khác KL và 4 sai khác PQ vẫn được công khai là kiểm tra gốc chưa đạt. Không dịch audio, loại mẫu hay đổi bảy tiêu chí thắng.

**Validation:** đã xác minh đủ 72 mẫu từ 64 nguồn official-val, giữ nguyên fold và không trùng nguồn test. 64 mẫu dùng T4, 8 biến thể bổ sung dùng MPS; phải báo giới hạn trộn thiết bị. Đã bắt đầu chấm trial thật sau kiểm tương đương bộ chấm trong bộ nhớ/tệp. Trial đầu bị ngắt bởi kiểm dung lượng và được giữ là FAIL trong tổng hạn mức 150; không chạy lại phép chấm có kết quả chưa lưu. Bộ chọn đang chạy tiếp sau sửa cách tính dung lượng, chưa có cấu hình được chọn hoặc đóng băng.

**Việc tiếp theo:** hoàn tất lượt B1 cố định; chọn tham số chỉ trên official-val; commit cấu hình đóng băng trước một lần chấm test. P1-full329 chỉ là phân tích thăm dò trên official-test. Chưa có kết quả người nghe B1; người dùng tự tuyển người nghe.

Nguồn: [phụ lục D1](TA_ADDENDUM_DIRECTION_B.md), [Step 0](B1_STEP0_CHECKS.md), [PQ audit](PQ_PREPROCESSING_AUDIT.md), [bản sửa đã được duyệt](PROPOSED_GATE_AMENDMENT.md), [bổ sung PQ](PROPOSED_GATE_AMENDMENT_PQ_ADDENDUM.md), [kiểm metadata](../../outputs/v16_20261108T162135Z/official-plan-binding-audit/result.json).
