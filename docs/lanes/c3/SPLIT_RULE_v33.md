# Quy tắc chia tập v33

Quy tắc này được commit trước khi xuất ID và không dùng kết quả phương pháp hay score để chọn nguồn.

- Namespace SHA256: `SC203-C3-v33-D1-20261120`. So sánh hash dạng hex rồi ID để phá hòa.
- Chỉ nhận inner TRAIN, 44.100 Hz ở input và target, cửa sổ 30 giây, đủ bảy biến thể 4/2/1, một cửa sổ và một split cho mỗi nguồn. Giữ nguồn có nhãn vocal hoặc instrumental đã được upstream khai báo.
- Loại union identity trong các cohort C1 đã commit, các manifest H cũ, danh sách exclusion đã khóa của C2 và 384 nguồn dev/confirm C2. Đọc identity, không đọc outcome. Nếu identity file C1 đang sửa thì chặn lock, không tự nhận phiên bản chưa commit.
- Chọn CONFIRM 600 nguồn trước, DEV_GATE 300 tiếp theo, DEV_FIT 150 tiếp theo, POWER_RESERVE 600 sau cùng. Mỗi tập chia bằng nhau cho năm nhóm; trong nhóm, chia đều nguyên cho các loại theo thứ tự tên. Mỗi ô loại có ít nhất một nửa nguồn vocal (làm tròn lên); phần còn lại instrumental. Riêng loại EQ `vocal` dùng toàn bộ nguồn vocal vì upstream chỉ áp lỗi đó vào nhạc có vocal. Chọn loại ít ứng viên trước rồi SHA256 theo tập/loại/nhãn/nguồn. Một nguồn có thể đủ điều kiện nhiều loại nhưng chỉ được chọn một lần.
- Neo là biến thể lỗi đơn, không hidden clipping, của loại được phân. Lưu toàn bộ bảy biến thể cùng nguồn, cùng split; source-level bootstrap giữ chúng cùng nhau. Cân bằng áp dụng cho neo; biến thể phụ không được gọi là cân bằng tuyệt đối. Thống kê theo loại và nhóm dùng macro riêng.
- POWER_RESERVE không được dùng huấn luyện, chỉnh hay chấm. Chỉ mở rộng CONFIRM theo E0 trên DEV_FIT và C1 ACK trước khi có kết quả IAD trên DEV_GATE; giữ nguyên 600 nguồn CONFIRM đầu. Nếu cần hơn reserve, phải có quyết định mới trước cổng.
- POOL_TRAIN gồm mọi nguồn hợp lệ còn lại. Xếp nguồn theo SHA256; xếp biến thể riêng trong mỗi nguồn. Lấy vòng thứ nhất một biến thể mỗi nguồn rồi vòng thứ hai, v.v.; 5.000 mục đầu là prefix chính xác của 20.000 mục. Manifest chỉ chứa metadata cần thiết, prompt và provenance.
- ID xuất ra là khóa metadata chờ C1 ACK, chưa phải cấp phép inference DEV_GATE/CONFIRM. D.2 được phép sinh S/latent chung sau ACK; mọi chấm arm vẫn theo cổng. Không đọc audio, score, test60 hoặc OFFICIAL trong bước này.

Sửa điều kiện metadata trước lock: lần xuất đầu ở commit `44a03e0de2` dừng trước khi tạo thư mục đầu ra vì không có ứng viên instrumental cho lỗi `vocal`. Không có ID nào được xuất hoặc khóa. Sửa duy nhất phân bổ vocal/instrumental của loại này; taxonomy, namespace, cỡ mẫu và quy tắc hash giữ nguyên. Đây là ràng buộc dữ liệu, không phải thay đổi theo kết quả âm thanh.
