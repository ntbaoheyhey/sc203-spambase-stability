# Đối chiếu upstream — không thay đổi prereg đang chạy

Đã kiểm qua GitHub API và diff ngày17/11/2026: [SonicMaster PR5](https://github.com/AMAAI-Lab/SonicMaster/pull/5), tác giả `zonnart17-collab`, tạo24/08/2026 13:35:56 UTC, head `cdf43061f2474e54ec91bd0b4903eb3e5d15a229`; trạng thái open, merged=false. Metadata và helper đọc được lưu trong `outputs/v27/provenance/upstream_pr5/`.

PR đã mô tả shortfall2040 samples của30s và đề xuất main645/carry215 frames, stride880640 samples, fixed duration30, kiểm shape, trim tail chính xác. Đây là prior art trực tiếp cho hình học clock; không thể trình bày shortfall/clock-fix là phát hiện đầu tiên của SC203. Các validation trong PR là tuyên bố tác giả; Codex không chạy chúng trong lượt đọc này.

Đã kiểm helper `fullsong_chunking.py:56–70`: vòng lặp còn `while start < total`, tăng start bằng stride sau mỗi chunk, không dừng khi end đã phủ total. Vì vậy đề xuất này không đồng nhất với chính sách bỏ chunk dư K1+; thay cả main/carry geometry cũng không phải arm S_fix chỉ restitch cùng chunks. Đây là đối chiếu mã, chưa là kết quả âm thanh.

Áp dụng: thêm nguồn vào R2/related work và quyết định paper sau đủ K verdict; giữ baseline/arms/cohort/gates đã commit, không thay mô hình nền sau khi thấy pilot. K1+ scale kiểm mức lặp lại của hiệu ứng đã khóa; K7 còn chờ long diagnostics. Chưa mở benchmark PR5 hoặc model khác.
