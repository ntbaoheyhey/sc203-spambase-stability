V15 kiểm toán kết quả phục hồi nhạc bằng baseline Copy, kiểm độc lập metric và các phép so sánh có truy vết. Checkpoint `0d8afa1`; PR giữ draft/open/unmerged. Kết quả validation tái sử dụng vẫn mang tính thăm dò, chưa có dữ liệu người nghe hoặc kiểm định phương pháp mới trên test.

R2-alt đã suy luận đủ s1 237/237 và s2 237/237 trên Mac MPS. Chấm baseline cố định trên 474 nguồn đang chạy bằng CPU; chưa có verdict toàn cohort được công nhận. Đây là **DEVICE DEVIATION**, không thay Kaggle R2. S1 tạo private dataset thành công nhưng đọc lại archive lỗi xử lý HTTP302, chưa kiểm remote hash; S2 verify HTTP403 và dừng. Không gửi Kaggle R2 mới hoặc phát lại intent.

Quyền chấm riêng Copy/SonicMaster và target trên 474 trước freeze đã được commit trước scoring. Không dùng 83 test hoặc 62 consumed để fit, chọn hay tune. P1 chỉ dùng 247 train + 82 validation; phương pháp mới trên test83 vẫn khóa đến FROZEN_SELECTION hợp lệ. Bộ kiểm độc lập tính lại trung bình, CI bootstrap và verdict; báo cáo chỉ được tạo sau khi các kiểm đạt. Controller tiếp nối dùng slot CPU 2 sau khi phân tích R2 nhả tài nguyên. Ba regression tests mới đạt, xác nhận chặn báo cáo khi audit lỗi, chặn khởi chạy sau hạn và không phát lại intent. Controller không tự Final Z.

FAD-CLAP CPU v2 hoàn tất core và 48 cấu hình F1. P13v2 PASS bằng Transformers độc lập cùng checkpoint, thứ hạng CPU/T4 giữ nguyên; P13 cũ vẫn FAIL. Apollo và Loudness_DSP đủ 64 nguồn validation, được chấm trên CPU; đều không đạt gate cải thiện Pareto. Oracle K4/8/16 trên 64 nguồn có CI, là thăm dò dùng target và không thay P1-full.

Bộ nghe đã QA: 24 nguồn chính + 2 luyện tập, 6 điều kiện/156 WAV, archive 430 tệp kiểm hash; hướng dẫn Việt/Anh, consent, screening, schema, phân tích synthetic và pilot/power sẵn. FixedBlend alpha 0 trùng Copy, DSP gần trùng sau cân loudness và được ghi rõ là control. Chưa có dữ liệu người nghe, chưa khóa N main, chưa liên hệ hoặc tuyển ai.

Bản thảo hiện hành là v2, 6 trang đã xem và kiểm 111 mục số liệu cùng trạng thái. Script cho bản cohort mới đã chuẩn bị; chưa nhận là có PDF mới. Bài SonicMaster gốc đã báo mel-SSIM input 0,777 cao hơn model 0,609 ở Table 3, Snippet All; riêng quan sát này không phải phát hiện mới của dự án. Nghiên cứu v15 có 21 nguồn toàn văn mới; CFP ISMIR 2027 chưa xác minh.

Phụ lục riêng thứ Hai có 2 trang/46 mục QA, đã push trước hạn 08/11/2026 21:00 Việt Nam. Gói v14 giữ nguyên. Ledger aajayagh 22,236672; lquangnhtt 1,798061; tổng 24,034733/60 T4-giờ, gate 58; WS4 dùng 0,341193 T4-giờ, không còn reservation. Mac không phát sinh T4-h.

Kiểm bảo toàn tại checkpoint trước: 999 registry pins và 19 tệp gói v14 khớp, không đổi script đang chạy. Bộ kiểm chức năng trước đó đạt 336/336; 3 kiểm mới nêu trên là lượt riêng. Staged integrity/path/secret audit PASS cho checkpoint này. GitHub Actions bị chặn trước thực thi do thanh toán/hạn mức; lint còn lỗi kế thừa. Không nhận CI xanh. Khoảng trống handoff lịch sử 231 phút được giữ; danh mục lệnh instrumented không được gọi là toàn bộ lịch sử shell/connector.

Tiếp tục đến 09/11/2026 07:00 Việt Nam hoặc STOP thật; chưa Final Z, chưa nghiệm thu toàn bộ.

- [Tài liệu hiện hành](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/CURRENT_ARTIFACTS.md)
- [Quy trình kiểm báo cáo](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/AUDIT_FOLLOWUP.md)
- [Handoff](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/HANDOFF_v15.md)
- [Bắt đầu pilot](https://github.com/ntbaoheyhey/sc203-spambase-stability/blob/research-v5-panel/docs/v15/listening_kit/PILOT_START_HERE.md)
