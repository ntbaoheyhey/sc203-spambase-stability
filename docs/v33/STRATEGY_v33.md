# Chiến lược SC203 v33

Nguồn có thẩm quyền: [REQUEST_C1_v33](REQUEST_C1_v33.md). D1 là hướng chính do người dùng chọn; D2 chỉ mở sau G1 KILL.

**Điều hành từ 22/11/2026.** Bảo chốt hai hướng chạy song song, venue cần CORE/ICORE chính thức và buổi nghe P3 do thành viên nhóm thực hiện sau freeze. Các trích dẫn v33 bên dưới ghi lại quyết định ở thời điểm ban đầu. [Phụ lục hiện hành](../v35/DINH_HUONG_NGHIEN_CUU.md)

## Trích nguyên văn mục 0

## 0. Vì sao có v33 (đọc một lần)
Người dùng yêu cầu dừng làm việc theo kiểu phản ứng. Claude đã đánh giá lại toàn bộ dự án: 32 phiên bản prompt trong 18 ngày, hướng đổi sau mỗi buổi họp; độ chặt chẽ cao nhưng dành cho các câu hỏi nhỏ; hướng có cơ sở nhất (FGD, decoder nhìn input) bị đóng băng ngày 11/11 vì hạ tầng mà chưa có một con số chất lượng. Văn liệu 2026 (SonicMaster, LOUDAR ISMIR 2026, bài phục hồi nhạc lịch sử trong latent 2610.00607, DiTSE) đều nói chất lượng bị autoencoder chặn và không bài nào cho decoder nhìn input. Người dùng đã chọn hướng D1. Từ giờ **bạn là người giữ luận điểm của bài báo**: mọi việc của bốn luồng phải lấp một ô trong bảng của paper.


## Trích nguyên văn tóm tắt chiến lược được cung cấp

- **Chẩn đoán:** không có luận điểm cố định; hướng tốt nhất bị bỏ vì hạ tầng; chặt chẽ sai chỗ; mẫu nhỏ; prompt dài; luồng chia theo chức năng; Antigravity nhận việc cần chính xác tuyệt đối; phụ thuộc Mac.
- **Hướng D1** (người dùng chọn 20/11 13:51 VN): giải mã có nhìn input; D2 (bài phân tích) là dự phòng và là mục mở đầu; D3 (tách stem rồi phục hồi) là probe 1 tuần có kill gate do C4 chạy.
- **Đóng góp dự kiến:** (1) phân tích định lượng trần codec theo 19 loại lỗi và theo stem; (2) decoder có nhìn input, cổng theo prompt, đặc trưng vocal, gắn vào SonicMaster đóng băng; (3) đường biên Pareto fidelity–quality với baseline tầm thường và mạnh, ablation, confirm, official test một lần, MUSHRA.
- **Người dùng đã cho phép (20/11):** MUSHRA nhỏ người nghe ngoài nhóm ở P3; tập ngoài chỉ để đánh giá.
- **Rủi ro:** lệch phân phối ẑ giữa TRAIN (checkpoint đã thấy) và test; chỉ thắng metric; hạ tầng nuốt thời gian.


## Giới hạn nguồn và cập nhật evidence

Yêu cầu C1.3 nhắc mục 5–7 của một chiến lược dài hơn, nhưng tệp người dùng cung cấp chỉ có mục 0 và bản tóm tắt mục 5. Tệp này chép đầy đủ hai phần hiện có, không tự tạo phần thiếu. Nội dung trích dẫn về novelty/test60 là lập luận ban đầu, không tự là fact đã kiểm: DisCoder có skip encoder–decoder cho music vocoding; AudioGAR có thử nghiệm TangoMusic. Test60 đã phát hành kết luận NO_DOMINANT_STAGE, không chứng minh codec và transformer bằng nhau. Cách viết paper phải theo [EVIDENCE_BOOK](EVIDENCE_BOOK.md) và G0, không lặp khẳng định tuyệt đối của bản chiến lược.

A1/Antigravity hiện không khả dụng. C1 trực tiếp xử lý G0, venue/deadline và kế hoạch MUSHRA; C2–C4 giữ vai trò K3. Tách vocal giữ ba vai trò: công cụ đo với pseudo-reference/sensitivity, đặc trưng điều kiện từ X trong ablation C2, và probe D3 có kill gate của C4.
