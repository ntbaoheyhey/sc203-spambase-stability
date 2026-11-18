# Phán quyết dùng test subset để định vị lỗi — v29

Nhận chỉ thị v29 lúc 2026-11-18T04:49:27.033145+00:00. Người dùng đã duyệt theo thông điệp reviewer: 18/11/2026 11:42 giờ Việt Nam (04:42 UTC). Minh Quân đặt định vị lỗi bằng tách vocal là ưu tiên chính; K-track chạy song song. Nguồn nguyên văn: [REQUEST_v29.md](REQUEST_v29.md).

Được dùng một tập nhỏ cố định từ phần official test đã chạm trong panel192, chỉ để định vị lỗi separator/VAE/transformer. Đây là ngoại lệ giới hạn đối với quy tắc test description-only trước đó. F8 vẫn trống; mọi nguồn test ngoài danh sách khóa giữ nguyên cho đánh giá cuối sau F8. Không chọn separator/arm/ngưỡng hoặc tune trên subset; không gọi kết quả là WIN. Mọi lựa chọn phương pháp chỉ trên TRAIN. V0 KILL giữ nguyên.

Phương án cần kiểm metadata trước khi khóa: 48 nguồn vocal (8 mỗi nhóm nominal đầu vào) và 12 no-vocal (2 mỗi nhóm), sáu nhóm. SHA256 của chuỗi seed 20261118 và source_id dùng xếp hạng trong từng ô; phải định nghĩa encoding chính xác trong prereg. Kiểm đủ nhãn/các phiên bản X,C,Cv,V,S, một input/source, provenance và owner mounting trước khi chọn. Không tự biến ambiguous thành no-vocal, không lấy thêm test ngoài panel nếu thiếu ô.

Trạng thái: AUTHORIZED_SCOPE, COHORT_NOT_LOCKED. Chưa chạy separator hoặc đo metric mới trên test. Phải ghi ID, SHA danh sách và commit trước execution. Tập sau khóa bất biến; không thay nguồn theo chất lượng hoặc availability sau khi thấy metric. Bảng nhóm/domain, paired source-bootstrap 10.000 draws, seed 20261118 cho v29; không đổi seed/gates K-track.

Giới hạn cần khóa trong learning/prereg: resum error không tự là bound sai số vocal nếu accompaniment được định nghĩa bằng residual; đồng thuận separator cũng chưa là ground truth. Các nhãn LOCALISED phải nêu phạm vi operational của phép đo. Chưa viết code hoặc chọn separator trước learning.
