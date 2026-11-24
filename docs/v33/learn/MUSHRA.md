# Học trước khi lập listening test

Nguồn đã đọc: [ITU-R BS.1534-3](https://www.itu.int/rec/R-REC-BS.1534-3-201510-I), đặc biệt §4–5; [webMUSHRA implementation](https://github.com/audiolabs/webMUSHRA); [DisCoder §IV-D](https://arxiv.org/html/2502.12759v1); [LOUDAR §3.2](https://arxiv.org/html/2608.01972v1); [FlashSR §III-C](https://arxiv.org/html/2501.10807v1). Không nghe audio để đọc các tài liệu này.

MUSHRA có reference công khai, hidden reference, thang 0–100 và hai anchor low-pass 3,5/7 kHz. BS.1534-3 khuyên đoạn khoảng 10 giây, tránh vượt 12 giây; training và kiểm năng lực người nghe là phần của thiết kế. Hai quy tắc post-screen liên quan reference thấp hơn 90 và mid-anchor cao hơn 90 ở hơn 15% item; nếu hơn 25% người chấm mid-anchor của một item trên 90, không dùng item ấy để loại người theo anchor đó. Không xóa outlier chỉ vì khác xu hướng.

Chuẩn không đặt một “n tối thiểu luôn đủ”: số người tùy variance và độ phân giải mong muốn; khoảng 20 có thể đủ khi điều kiện được kiểm soát chặt. Ví dụ thực tế khác nhau: DisCoder có 9 chuyên gia và 10 đoạn 5 giây; LOUDAR có 13 người (11 có kinh nghiệm), 4+12 trial; FlashSR có 21 người mỗi nhóm audio nhưng dùng thang 1–5, không gọi đó là MUSHRA chuẩn. Các con số này là ví dụ, không phải power calculation cho SC203.

Áp dụng: dự trù 24 người hợp lệ bên ngoài nhóm, 12 nguồn độc lập, đoạn 10 giây; hệ thống/clip/margins khóa trước nghe. Pilot chỉ kiểm giao diện, độ dài và lỗi transport; không điều chỉnh model. Người nghe và nguồn đều là đơn vị biến thiên; không coi tổng ratings là n độc lập. C3 tạo package, người thật tuyển/chạy. Nếu điều kiện nghe từ xa hoặc panel không đạt điều kiện chuẩn, báo “MUSHRA-style” và nêu deviation. Gói hiện tại chỉ là đề xuất P3, không có người đã tuyển hoặc điểm số.
