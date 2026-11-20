# D.8 — Gói người nghe P3

Chuẩn bị cấu hình và luật trước outcome; chưa tuyển người hoặc mở CONFIRM. Nguồn: [ITU-R BS.1534-3](https://www.itu.int/dms_pubrec/itu-r/rec/bs/R-REC-BS.1534-3-201510-I!!PDF-E.pdf), [webMUSHRA experimenter](https://github.com/audiolabs/webMUSHRA/blob/master/doc/experimenter.md), [webMUSHRA implementation](https://github.com/audiolabs/webMUSHRA). Dùng hidden reference, hai low-pass anchors, xáo trộn điều kiện và huấn luyện thao tác. Screening phải giữ cả ngoại lệ anchor không đủ suy giảm.

Chọn 20 nguồn CONFIRM theo 5 nhóm và vocal strata bằng metadata/seed; không chọn đoạn vì phương pháp thắng. Mỗi nguồn một đoạn12giây, bốn hệ thống đã khóa cộng hidden reference/anchors. Đây là đề xuất triển khai, không suy power từ số rating. Mô hình phân tích phải giữ biến thiên theo người và nguồn; C1 khóa cỡ mẫu trước tuyển. Giữ gain chung giữa arm để không xóa lỗi volume; cần báo adaptation này nếu khác quy trình chuẩn.
