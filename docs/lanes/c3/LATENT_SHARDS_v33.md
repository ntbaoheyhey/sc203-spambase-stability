# Shard latent v33

Plan giữ nguyên thứ tự và membership đã khóa: 100 shard, mỗi shard 200 mục; 25 shard đầu đúng prefix 5.000, toàn bộ là 20.000 mục của 18.261 nguồn. Metadata nằm ở outputs/lanes/c3/provenance/latent_shards_v33.json; đây là kế hoạch, chưa phải dữ liệu đã sinh.

Mỗi job giữ nguyên SM5 PR5 FP32, TF32 true/true, Euler 10, guidance 1, seed 0 và geometry đã khóa. Checkpoint sau 3.600 giây worker hoặc trước 12 GB artifact. Admission đòi quota session đủ thêm 1.800 giây để hoàn tất request đang chạy và ghi checkpoint. Khi có lỗi từng mục, notebook thoát bình thường với PARTIAL_CHECKPOINT, giữ failure và remaining IDs; chỉ verifier xác nhận đủ coverage mới là complete release.

Resume kiểm split/config/source hashes và từng file trước khi copy vào output mới. Record gốc giữ nguyên byte, output mới không phụ thuộc symlink tới mount tạm. Hai test mới bảo vệ tính đầy đủ của bản copy và từ chối file bị sửa; tổng 5 test metadata/infrastructure pass. Tensor/audio/model vẫn chỉ xử lý trên Kaggle.

Các shard DEV_FIT dùng offset/count chia hết cho 7 để giữ trọn biến thể từng nguồn. Chưa tạo shard DEV_GATE/CONFIRM hoặc dùng POWER_RESERVE. Các gói cũ v32 không được submit.

Ngày 20/11, tiếp tục D.2 bằng CPU stage đúng shard kế tiếp offset200/count200 trên cementtttt; không đổi membership hoặc đưa vào E3 frozen147. Giữ shard đầu148records+52staged chờ quota GPU đủ5400s. Quota cementtttt14:51UTC còn0.9556997083session-hours, dưới deadline+flush của latent và dưới phương án D3 mộtgiờ; đây chỉ readiness snapshot, không admission. StageCPU không gọi model/metric và giữ dữ liệu lớn trênKaggle. Chỉ chuẩn bị một shard kế tiếp để tránh dồn dữ liệu trước GPU.
