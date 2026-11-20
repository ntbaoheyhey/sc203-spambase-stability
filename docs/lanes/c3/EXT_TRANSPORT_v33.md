# EXT: checkpoint sau lỗi tải archive

EXT-r2 không thêm nguồn mới: 58/100 nguồn được giữ nguyên byte từ r1; lỗi ChunkedEncodingError xảy ra khi tải archive, trước kiểm archive mới. Đây là lỗi vận chuyển, chưa phải kết quả mô hình hoặc đánh giá.

Kaggle private vanthinhh/sc203-c3-v33-ext-clean-r2, version 1, có trạng thái session COMPLETE nhưng worker PARTIAL_CHECKPOINT. Kết quả SHA256 d733c63b5e3713951ecfa55eb39a27f29b82f4bce0b339b90e005b718fd55cd3; parent 33f80568a7142b68d9774eb2ca672fbd74ba81b98835bcbe02741741afd99d38. Receipt outputs/lanes/c3/provenance/c3-v33-ext-clean-r2_verified.json đối chiếu từng record và toàn bộ danh sách với r1. Không có fresh archive verification; không tính 58 nguồn như dữ liệu mới. Không có CI vì đây là số đếm kiểm toàn bộ metadata.

Kết quả và 58 record giữ tại outputs/lanes/c3/jobs/c3-v33-ext-clean-r2/collected/c3-v33-ext-clean/. Sửa tiếp theo chỉ thay transport trên Kaggle: resume byte range có kiểm Content-Range và checksum toàn file; không đổi membership, crop, license hoặc dữ liệu gốc. Model, metric và degradation calls đều bằng 0; audio không tải về Mac.

Theo C1-070/EXT_SCOPE, giữ 12 RIR chưa đủ license/preprocessing ở trạng thái không dùng. Phone IR 20/20 đã kiểm CC BY 4.0. EXT chỉ đánh giá sau system freeze, không huấn luyện hoặc tuning và chưa tạo quyền chạy metric/degradation.

Bản sửa R3 đã có source và 11 kiểm thử transport pass. Dùng range 64 MiB với strong ETag hoặc Last-Modified đã kiểm theo Date; kiểm MD5 toàn archive trước extract. HEAD chỉ xác nhận size 22.656.664.047 byte và Last-Modified, không chứng minh GET hỗ trợ range. Chưa có kết quả R3; không coi test giả là xác minh archive thật. Cơ chế tiếp tục byte nằm trong một session, còn checkpoint qua session vẫn là 58 record/audio đã hoàn tất.
