# Truyền embedding đúng giá trị, không đổi FAD

17/11/2026. Metadata whole CLAP đã thu không round-trip chính xác qua float32. Factory cũ có assertion ngăn làm tròn; chưa có FAD science package nào được tạo bằng đường lỗi này.

Remedy 1: giữ float64 little-endian chính xác, hai shard raw/aligned. Mỗi tài khoản nhận bản private riêng qua hai CPU kernels chỉ ghi metadata, không audio/model/metric. FAD worker mount hai shard cùng owner, đối chiếu SHA256 bytes và SHA256 JSON canonical toàn embedding trước tính. Giữ nguyên source IDs/order, arms, pinned FAD, bootstrap seed/draws, CI, gates và raw-primary/aligned-sensitivity.

Tách shard chỉ tránh giới hạn source 1MB, không tách estimator hoặc resampling. Factory giữ size guard trước mọi save, không ghi đè package đã có và đợi transport COMPLETE/hash PASS trước tạo FAD. Fixture Kaggle kiểm round-trip cả64/56, nhận dạng arm/alignment, từ chối payload hỏng và worker giao đúng vectors cho hàm thống kê ghim. Không chạy numerical tests trên Mac.
